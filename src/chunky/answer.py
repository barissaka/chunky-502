"""Step 6: question -> hybrid retrieval (top_k articles) -> prompt -> open LLM on Vertex AI (MaaS) -> answer with citations.

Usage (from a notebook or script):
    cfg = load_config()
    embedder = Embedder(cfg["embedding"]["model"], cfg["embedding"]["revision"], cfg["embedding"]["max_tokens"])
    index = load_index()
    result = answer("Şehir içinde hız sınırı nedir?", embedder, index, cfg)
    # a later turn of the same session (CHUNKY-226, US-12): pass the earlier messages
    result = answer("Otomobil", embedder, index, cfg, history=[
        {"role": "user", "content": "Otoyolda 130 ile gidiyordum, ceza alır mıyım?"},
        {"role": "assistant", "content": "Netleştirmem gereken bir nokta var: ..."}])

Authentication: Application Default Credentials (run `gcloud auth application-default login` once).
"""

import re
import time

import google.auth
import google.auth.transport.requests
import requests

from chunky.clarify import history_messages, is_clarifying, retrieval_query  # CHUNKY-226 (US-12)
from chunky.guard import DECLINE_REPLY, has_advice_notice, is_decline  # added: barissaka, CHUNKY-130 (US-06)
from chunky.index import ROOT, search
from chunky.privacy import mask_history, mask_personal_data  # added: ekindenizozturk, CHUNKY-132 (EN-32)
from chunky.refs import build_reference_map, expand_hits, hub_articles  # CHUNKY-179 (E5)

# Chunk IDs as produced by chunk.py, e.g. KTK-m48, SAĞLIK-m4, KTY-cetvel4, KTK-m65A, KTK-islenemeyen.
# Models sometimes write the hyphen as a Unicode variant (e.g. U+2011 non-breaking hyphen), so any dash is accepted.
CHUNK_ID = re.compile(r"(KTK|KTY|KURS|SAĞLIK|MUAYENE|SKUTER)[-‐-―−]([A-Za-z0-9]+)")


def citation_label(c):
    """Human-readable citation: document title, article label, heading, version date."""
    heading = f" – {c['article_heading']}" if c["article_heading"] else ""
    return f"{c['doc_title']}, {c['article_label']}{heading} (version {c['version_date']})"


def format_context(hits):
    blocks = [f"[{c['chunk_id']}] {citation_label(c)}\n{c['text']}" for _, c in hits]
    return "\n\n---\n\n".join(blocks)


def call_llm(messages, gen):
    """Calls an open model served by Vertex AI as a managed API (OpenAI-compatible chat completions)."""
    creds, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    creds.refresh(google.auth.transport.requests.Request())
    url = (
        f"https://{gen['location']}-aiplatform.googleapis.com/v1/projects/{gen['project']}"
        f"/locations/{gen['location']}/endpoints/openapi/chat/completions"
    )
    body = {"model": gen["model"], "messages": messages, "temperature": gen["temperature"]}
    # --- changed: barissaka, CHUNKY-191 (EN-33, US-11), time limit and retry ---
    # was: r = requests.post(url, headers={"Authorization": f"Bearer {creds.token}"}, json=body, timeout=180)
    # About 3 of 100 calls stalled for 65-85 s, while a normal call takes 5-11 s
    # (docs/eval/runs/2026-11-24_response_time.jsonl). The time limit and the number of attempts
    # can now be set as generation.timeout_s and generation.attempts in config/rag.yaml: a call
    # that sends no reply within timeout_s seconds is dropped and sent again, at most `attempts`
    # times in total. The defaults keep the earlier behaviour (180 s, one attempt): the team
    # decides the values after the reranker is added. The second measured run used 25 s and 2 attempts.
    # --- changed: zehranur, CHUNKY-185 (US-07 AC2), default time limit 60 s ---
    # was: timeout_s, attempts = gen.get("timeout_s", 180), gen.get("attempts", 1)
    # US-07 and US-11 allow at most 60 s for an answer, so without a setting in config/rag.yaml the
    # request now waits 60 s (one attempt) instead of 180 s. With retries, keep timeout_s x attempts
    # below 60 s in config/rag.yaml (for example 25 s x 2 attempts), otherwise the user waits longer.
    timeout_s, attempts = gen.get("timeout_s", 60), gen.get("attempts", 1)
    # --- end of change: zehranur, CHUNKY-185 ---
    for attempt in range(1, attempts + 1):
        try:
            r = requests.post(url, headers={"Authorization": f"Bearer {creds.token}"}, json=body, timeout=timeout_s)
            break
        except requests.exceptions.Timeout:
            if attempt == attempts:
                raise
    # --- end of change: barissaka, CHUNKY-191 ---
    r.raise_for_status()
    data = r.json()
    usage = dict(data.get("usage") or {})  # changed: barissaka, CHUNKY-191. was: data.get("usage", {}) passed on directly
    usage["llm_attempts"] = attempt  # added: barissaka, CHUNKY-191. 1 = answered at the first try, 2 = after one retry
    # --- changed: zehranur, CHUNKY-185 (US-07) ---
    # was: return data["choices"][0]["message"]["content"], usage
    # The model may return "content": null (for example when its reasoning used all tokens). Return ""
    # so that the page shows the Turkish "empty answer" message instead of crashing on None.
    content = data["choices"][0]["message"].get("content") or ""
    # --- end of change: zehranur, CHUNKY-185 ---
    return content, usage


# CHUNKY-179 (E5): reference map of the loaded index, built once per index (chunk ID -> referenced chunk IDs).
_REFERENCES = {}


def expand_by_references(hits, index, ret):
    """Add the articles that the retrieved articles refer to (one hop), as configured in `retrieval`.

    Args:
        hits (list[tuple[float, dict]]): retrieved (score, payload) pairs, best first.
        index (tuple): the loaded index (dense, sparse, payload) from index.load_index.
        ret (dict): the `retrieval` section of config/rag.yaml; uses expand_per_hit, expand_max_added,
            expand_hub_min and expand_max_chars (each optional).

    Returns:
        tuple[list[tuple[float, dict]], list[str]]: the hits followed by the added articles, and the added IDs.
    """
    payload = index[2]
    if id(payload) not in _REFERENCES:
        ref_map, _ = build_reference_map(payload)
        _REFERENCES.clear()
        _REFERENCES[id(payload)] = (ref_map, {c["chunk_id"]: c for c in payload})
    ref_map, by_id = _REFERENCES[id(payload)]
    skip = hub_articles(ref_map, ret["expand_hub_min"]) if ret.get("expand_hub_min") else ()
    return expand_hits(hits, ref_map, by_id, max_added=ret.get("expand_max_added"),
                       max_chars=ret.get("expand_max_chars"), per_hit=ret.get("expand_per_hit"), skip=skip)


def prepare_request(question, embedder, index, cfg, history=None):
    """Everything before the model call: masking, retrieval, reference expansion and the prompt.

    added: barissaka, CHUNKY-142 (README install check). Moved out of answer() without changes, so that the
    --no-llm mode of chunky.ask shows exactly what answer() sends to the model.

    Args:
        question, embedder, index, cfg, history: as in answer().

    Returns:
        dict: "question" (masked), "query" (the text that was searched), "hits" (the articles given to the
        model, as (score, payload) pairs, best first), "added" (IDs of the articles added by reference
        expansion, at the end of "hits") and "messages" (the messages for the model).
    """
    # --- added: ekindenizozturk, CHUNKY-132 (EN-32), personal data masking ---
    # ID and plate numbers are replaced before the question is searched, sent to the model
    # or returned, so they do not leave this process (see src/chunky/privacy.py).
    question = mask_personal_data(question)
    history = mask_history(history)
    # --- end of addition: ekindenizozturk, CHUNKY-132 ---
    ret, gen = cfg["retrieval"], cfg["generation"]
    # CHUNKY-226 (US-12, AD-11): a later turn is searched together with the user's previous question(s),
    # and the last turn(s) of the session are passed to the model. retrieval.history_questions = 0 turns this off.
    n_history = ret.get("history_questions", 1)
    query = retrieval_query(question, history, n_history)
    hits = search(query, embedder, index, k=ret["top_k"], sparse_weight=ret["sparse_weight"])
    added = []
    if ret.get("expand_refs"):  # CHUNKY-179 (E5): also give the model the articles the retrieved ones refer to
        hits, added = expand_by_references(hits, index, ret)
    system_prompt = (ROOT / "prompts" / f"{gen['prompt']}.txt").read_text(encoding="utf-8")
    messages = [
        {"role": "system", "content": system_prompt},
        *history_messages(history, n_history),  # CHUNKY-226 (US-12): earlier turn(s) of the session
        {"role": "user", "content": f"Articles:\n\n{format_context(hits)}\n\nQuestion: {question}"},
    ]
    return {"question": question, "query": query, "hits": hits, "added": added, "messages": messages}


def answer(question, embedder, index, cfg, history=None):
    """Answer one turn of a session: retrieval, one LLM call, decline path and citation check.

    Args:
        question (str): the user's question or reply in this turn.
        embedder (Embedder): the embedding model.
        index (tuple): the loaded index (dense, sparse, payload) from index.load_index.
        cfg (dict): config/rag.yaml; uses the `retrieval` and `generation` sections.
        history (list[dict] | None): earlier messages of the session, oldest first, each with "role"
            ("user" or "assistant") and "content" (CHUNKY-226, US-12). None or [] for the first turn.

    Returns:
        dict: the answer, its citations and the run details (see the keys below).
    """
    start = time.time()
    gen = cfg["generation"]
    # changed: barissaka, CHUNKY-142. The steps before the model call are now in prepare_request (unchanged).
    request = prepare_request(question, embedder, index, cfg, history)
    question, query, hits, added = (request[key] for key in ("question", "query", "hits", "added"))
    text, usage = call_llm(request["messages"], gen)
    # Normalize cited IDs to the plain-hyphen form used in chunks.jsonl.
    text = CHUNK_ID.sub(lambda m: f"{m[1]}-{m[2]}", text)
    # --- added: barissaka, CHUNKY-130 (US-06), decline path ---
    # If the model says the texts do not cover the question, return the fixed reply only.
    declined = is_decline(text)
    if declined:
        text = DECLINE_REPLY
    # --- end of addition: barissaka, CHUNKY-130 ---

    # Citation check: every cited ID must be one of the retrieved articles.
    retrieved = {c["chunk_id"]: c for _, c in hits}
    cited = list(dict.fromkeys(f"{doc}-{rest}" for doc, rest in CHUNK_ID.findall(text)))
    return {
        "question": question,
        "answer": text,
        "retrieval_query": query,  # CHUNKY-226 (US-12). The question joined with the previous one(s), if any
        "clarifying": is_clarifying(text),  # CHUNKY-226 (US-12). True = the reply is one clarifying question
        "declined": declined,  # added: barissaka, CHUNKY-130 (US-06). True = the answer is the fixed out-of-scope reply
        "advice_notice": has_advice_notice(text),  # added: barissaka, CHUNKY-130 (US-06). True = the answer ends with the no-advice notice
        "sources": [citation_label(retrieved[i]) for i in cited if i in retrieved],
        "cited": cited,
        "unknown_citations": [i for i in cited if i not in retrieved],
        "retrieved": list(retrieved),  # includes the articles added by reference expansion
        "added_by_expansion": added,  # CHUNKY-179 (E5). Articles added because a retrieved article refers to them
        "model": gen["model"],
        "prompt": gen["prompt"],
        "seconds": round(time.time() - start, 1),  # end-to-end: retrieval + LLM call
        "llm_attempts": usage.get("llm_attempts"),  # added: barissaka, CHUNKY-191 (US-11). 2 = the first model call got no reply in time and was sent again
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),  # includes the model's reasoning tokens, if any
    }