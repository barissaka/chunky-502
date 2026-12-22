"""Chunky web interface: Streamlit chat page for the traffic legislation assistant.

Jira: US-09 / CHUNKY-125 (question box and answer area), EN-15 / CHUNKY-165 (interface
framework and /ask connection), US-04 (new chat button).

The page has two modes and one screen:

* Local mode (default): calls the team pipeline in ``src/chunky`` directly, the same
  function as ``notebooks/05_answer_check.ipynb`` (``chunky.answer.answer``). Retrieval
  runs on this laptop with the bge-m3 index; the answer comes from the model set in
  ``config/rag.yaml`` (Google Cloud Vertex AI).
* API mode: if ``CHUNKY_API_URL`` is set in ``src/ui/.env``, each question is sent to
  ``POST {CHUNKY_API_URL}/ask`` instead (contract: ``docs/ask-endpoint-contract.md``).

Prerequisites (README, "Running the baseline"): ``pip install -e .`` in the virtual
environment, the index built with ``python -m chunky.index``, and
``gcloud auth application-default login``.

All Turkish texts shown on the page are in ``texts.py`` (dictionary ``T``); the theme is in
``.streamlit/config.toml``, which Streamlit reads only when started from this folder.

Run from ``src/ui``:  ``python -m streamlit run app.py``  ->  http://localhost:8501
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import requests
import streamlit as st

from chunky.privacy import mask_personal_data  # added: ekindenizozturk, CHUNKY-132 (EN-32)
from chunky.interaction_log import write_turn  # added: zehranur, CHUNKY-222 (US-13)
from logic import MAX_QUESTION_CHARS, DelayError, UIError, check_question, local_error  # added: zehranur, CHUNKY-185 (US-07)
from logic import coverage_markdown, load_documents  # added: zehranur, CHUNKY-138 (US-05)
from texts import DOC_NAMES, T

ROOT = Path(__file__).resolve().parent
# removed: zehranur, CHUNKY-185 (US-07). MAX_QUESTION_CHARS = 1000 now comes from logic.py


# ----------------------------------------------------------------------------- .env settings
def _load_env() -> None:
    """Load ``src/ui/.env`` into the process environment.

    Uses python-dotenv when it is installed; otherwise reads ``KEY=VALUE`` lines with a
    small built-in parser. Variables already set in the environment are not overwritten.

    Returns:
        None. The values are written to ``os.environ``.
    """
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
        return
    except ImportError:
        pass
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_env()
API_URL = os.environ.get("CHUNKY_API_URL", "").strip().rstrip("/")
# changed: zehranur, CHUNKY-185 (US-07 AC2, US-11). was: "600". An answer may take at most 60 s.
API_TIMEOUT = float(os.environ.get("CHUNKY_API_TIMEOUT_S", "60"))
API_MODE = bool(API_URL)

# removed: zehranur, CHUNKY-185 (US-07). class UIError now comes from logic.py


# ----------------------------------------------------------------------------- local mode: the team pipeline
if not API_MODE:
    from chunky.answer import answer as chunky_answer
    from chunky.clarify import clarifying_options  # CHUNKY-226 (US-12)
    from chunky.index import ROOT as REPO_ROOT
    from chunky.index import Embedder, load_config, load_index

    CFG = load_config()

    @st.cache_resource(show_spinner=False)
    def _pipeline():
        """Load the embedding model and the search index once per server process.

        Streamlit keeps the result in memory (``st.cache_resource``), so later questions
        and page reloads do not load bge-m3 again. An exception is not cached, so the page
        retries after the index has been built.

        Returns:
            tuple: ``(embedder, index, by_id)`` where ``embedder`` is the bge-m3
            ``chunky.index.Embedder``, ``index`` is the tuple returned by
            ``chunky.index.load_index()`` and ``by_id`` maps each ``chunk_id`` to its
            chunk record (title, article label, heading, version date, text).

        Raises:
            UIError: if the index folder (``index/bge-m3``) does not exist.
        """
        emb = CFG["embedding"]
        try:
            index = load_index()
        except FileNotFoundError:
            print("[app] hint: index/bge-m3 not found; run `python -m chunky.index`", flush=True)  # added: zehranur, CHUNKY-185 (US-07 AC4)
            raise UIError(T["err_index_missing"])
        embedder = Embedder(emb["model"], emb["revision"], emb["max_tokens"])
        by_id = {c["chunk_id"]: c for c in index[2]}
        return embedder, index, by_id


# removed: zehranur, CHUNKY-185 (US-07). _local_error moved to logic.py as local_error(e, project),
# so that it can be unit-tested without starting Streamlit.


def answer_local(question: str, history: list[dict] | None = None) -> dict:
    """Answer a question with the team pipeline and shape the result for the page.

    Calls ``chunky.answer.answer`` with the settings of ``config/rag.yaml`` and converts its
    result into the same fields as the /ask contract, so that both modes are shown by the
    same code.

    Args:
        question: the user's question, already stripped and cut to
            ``MAX_QUESTION_CHARS``.
        history: earlier messages of this chat, oldest first, as ``role``/``content``
            pairs (CHUNKY-226, US-12); ``None`` for the first question.

    Returns:
        dict: ``request_id``, ``question``, ``answer``, ``refused`` and ``refusal_reason``
        (an empty answer counts as refused), ``sources`` (one entry per cited article that
        was also retrieved: ``id``, ``document``, ``header``, ``version_date``, ``text``),
        ``unknown_citations`` (cited ids that were not retrieved), ``config`` (model,
        prompt, ``top_k``, sparse weight), ``timings`` (``total_s``) and ``usage``
        (prompt and completion tokens).

    Raises:
        DelayError: if the model sends no reply within ``generation.timeout_s`` (US-07 AC2).
        UIError: if the pipeline fails in any other way, or the model returns an empty answer;
            the message comes from ``logic.local_error``.
    """
    embedder, index, by_id = _pipeline()
    gen, ret = CFG["generation"], CFG["retrieval"]
    with st.spinner(T["spinner_answering"]):
        try:
            r = chunky_answer(question, embedder, index, CFG, history=history)  # changed: CHUNKY-226 (US-12). was: no history
        except Exception as e:
            # changed: zehranur, CHUNKY-185 (US-07). was: raise UIError(_local_error(e))
            # A timeout raises DelayError, so that the page offers "Tekrar dene".
            cls = DelayError if isinstance(e, requests.exceptions.Timeout) else UIError
            raise cls(local_error(e, gen["project"]))
    text = (r["answer"] or "").strip()
    # added: zehranur, CHUNKY-185 (US-07 AC1). An empty answer is a system failure, not a refusal:
    # before, it was shown as "Lütfen trafik mevzuatıyla ilgili bir soru yazın", as if the user were at fault.
    if not text:
        raise UIError(T["empty_answer"])
    sources = []
    for cid in r["cited"]:
        c = by_id.get(cid)
        if c is None or cid not in r["retrieved"]:
            continue  # cited but not retrieved: left out of the sources and shown as a warning
        heading = f" – {c['article_heading']}" if c.get("article_heading") else ""
        sources.append({
            "id": cid,
            "document": c.get("doc_title") or DOC_NAMES.get(c.get("doc_code"), c.get("doc_code")),
            "header": f"{c.get('doc_title', cid)}, {c.get('article_label', cid)}{heading}",
            "version_date": c.get("version_date"),
            "pages": None,
            "score": None,
            "text": c["text"][:4000],
        })
    declined = bool(r.get("declined"))  # added: barissaka, CHUNKY-130 (US-06). True = fixed out-of-scope reply
    return {
        "request_id": "local-" + time.strftime("%Y%m%d-%H%M%S"),
        "question": question,
        # changed: zehranur, CHUNKY-185 (US-07). An empty answer now raises UIError above, so text is never empty here.
        # was: "answer": text or T["empty_answer"], "refused": declined or not text,
        #      "refusal_reason": "not_in_corpus" if declined else (None if text else "empty_or_invalid")
        "answer": text,
        "refused": declined,  # changed: barissaka, CHUNKY-130 (US-06)
        "refusal_reason": "not_in_corpus" if declined else None,  # changed: barissaka, CHUNKY-130 (US-06)
        "clarifying": bool(r.get("clarifying")),  # added: CHUNKY-226 (US-12). True = the reply is one clarifying question
        "advice_notice": bool(r.get("advice_notice")),  # added: barissaka, CHUNKY-130 (US-06). True = answer ends with the no-advice notice
        "sources": sources,
        "unknown_citations": r.get("unknown_citations", []),
        "config": {"model": r["model"], "prompt": r["prompt"], "k": ret["top_k"], "sparse_weight": ret["sparse_weight"]},
        "timings": {"total_s": r["seconds"]},
        "usage": {"prompt_tokens": r.get("input_tokens"), "completion_tokens": r.get("output_tokens")},
    }


# ----------------------------------------------------------------------------- API mode
def api_health() -> dict | None:
    """Ask the /ask service whether it is running (``GET {CHUNKY_API_URL}/health``).

    Returns:
        dict | None: the service's health record (for example ``corpus_version``,
        ``embedding_model``, ``reranker_model``) if it answers with HTTP 200 within
        5 seconds; ``None`` otherwise.
    """
    try:
        r = requests.get(f"{API_URL}/health", timeout=5)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def answer_api(question: str, opts: dict | None) -> dict:
    """Send a question to the /ask service and return its answer.

    Args:
        question: the user's question, already stripped and cut to
            ``MAX_QUESTION_CHARS``.
        opts: retrieval options chosen in the sidebar (``rerank``, ``k``, ``top``), or
            ``None`` to use the service defaults.

    Returns:
        dict: the service's answer with the contract fields (``answer``, ``sources``,
        ``config``, ``timings``, ``usage`` and so on); missing optional fields are filled
        with empty defaults. A refusal (HTTP 422 with code ``rejected``) is returned as an
        answer with ``refused = True`` and the matching Turkish refusal text.

    Raises:
        DelayError: on a timeout or HTTP 504 (US-07 AC2).
        UIError: on a connection error, or HTTP 400, 503 or any other error status, with a
            Turkish message.
    """
    payload: dict = {"question": question, "client": {"name": "streamlit-ui", "version": "0.2"}}
    if opts:
        payload["options"] = opts
    try:
        with st.spinner(T["spinner_waiting_api"]):
            r = requests.post(f"{API_URL}/ask", json=payload, timeout=API_TIMEOUT)
    except requests.exceptions.Timeout:
        raise DelayError(T["err_timeout"])  # changed: zehranur, CHUNKY-185 (US-07 AC2). was: UIError
    except requests.exceptions.RequestException:
        raise UIError(T["err_connection"])  # changed: zehranur, CHUNKY-185 (US-07 AC4). was: .format(url=API_URL)
    if r.status_code == 200:
        data = r.json()
        for key, default in (("refused", False), ("refusal_reason", None), ("sources", []),
                             ("config", {}), ("timings", {}), ("usage", {}), ("unknown_citations", [])):
            data.setdefault(key, default)
        return data
    body = {}
    try:
        body = r.json()
    except ValueError:
        pass
    err = body.get("error", {}) if isinstance(body, dict) else {}
    if r.status_code == 422 and err.get("code") == "rejected":  # contract section 3: a refusal, not an error
        reason = err.get("reason", "default")
        return {"request_id": body.get("request_id", "-"), "question": question,
                "answer": T["refusal"].get(reason, T["refusal"]["default"]), "refused": True,
                "refusal_reason": reason, "sources": [], "unknown_citations": [],
                "config": {}, "timings": {}, "usage": {}}
    if r.status_code == 400:
        raise UIError(T["err_bad_request"])
    if r.status_code == 503:
        raise UIError(T["err_model_unavailable"])
    if r.status_code == 504:
        raise DelayError(T["err_timeout"])  # changed: zehranur, CHUNKY-185 (US-07 AC2). was: UIError
    print(f"[app] /ask service returned HTTP {r.status_code}", flush=True)  # added: zehranur, CHUNKY-185 (US-07 AC4)
    raise UIError(T["err_generic"])  # changed: zehranur, CHUNKY-185 (US-07 AC4). was: .format(code=r.status_code)


# ----------------------------------------------------------------------------- page
st.set_page_config(page_title=T["page_title"], page_icon="🚦", layout="wide", initial_sidebar_state="collapsed")

# Hide the toolbar menu and the Deploy button (the sidebar toggle stays) and add the fixed
# AI notice under the chat box (mockup: docs/images/ui-mockup-v1.png).
st.markdown(
    f"""<style>
    [data-testid="stAppDeployButton"], .stAppDeployButton, [data-testid="stMainMenu"], #MainMenu {{ display: none !important; }}
    [data-testid="stBottomBlockContainer"]::after {{ content: "{T['ai_notice']}"; display: block; text-align: center;
        font-size: 0.75rem; color: #6b7280; padding: 6px 0 2px 0; }}
    [data-testid="stBottomBlockContainer"] {{ padding-bottom: 0.6rem; }}
    /* added: barissaka, CHUNKY-200 (US-04 AC3): "Yeni Sohbet" stays visible while the chat is scrolled */
    div:has(> .st-key-heading_row) {{ position: sticky; top: 3.75rem; z-index: 100; background: #ffffff; }}
    </style>""",
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if API_MODE and "health" not in st.session_state:
    st.session_state.health = api_health()

with st.sidebar:
    st.title(T["sidebar_title"])
    st.caption(T["sidebar_caption"])
    if API_MODE:
        st.markdown(T["mode_api"].format(url=API_URL))
        h = st.session_state.health
        if h:
            st.success(T["health_ok"].format(corpus=h.get("corpus_version", "?")))
    else:
        st.markdown(T["mode_local"])

    st.subheader(T["settings_header"])
    opts: dict = {}
    if API_MODE:
        with st.expander(T["advanced_expander"]):
            rerank = st.toggle(T["opt_rerank"], value=True)
            k = st.slider(T["opt_k"], 5, 40, 20, step=5)
            top = st.slider(T["opt_top"], 1, 10, 5)
        if not (rerank and k == 20 and top == 5):  # send options only if changed
            opts = {"rerank": rerank, "k": k, "top": top}
    else:
        gen, ret = CFG["generation"], CFG["retrieval"]
        st.markdown(T["settings_local"].format(
            model=gen["model"], prompt=gen["prompt"], k=ret["top_k"], sw=ret["sparse_weight"]))
    show_text = st.toggle(T["opt_show_text"], value=False)

    st.divider()
    if API_MODE:
        h = st.session_state.health or {}
        if h.get("embedding_model"):
            st.markdown(T["models_line"].format(embedding=h.get("embedding_model"), reranker=h.get("reranker_model", "-")))
    else:
        try:
            n_chunks = sum(1 for _ in open(REPO_ROOT / CFG["corpus"]["chunks"], encoding="utf-8"))
            st.markdown(T["corpus_line"].format(n_chunks=n_chunks))
        except OSError:
            pass
        st.markdown(T["models_line_local"].format(embedding=CFG["embedding"]["model"]))
    st.divider()
    st.caption(T["disclaimer"])
    st.caption(T["ai_disclaimer"])


# --- added: barissaka, CHUNKY-130 (US-06), decline path ---
def show_answer(target, text: str, result: dict | None) -> None:
    """Write an answer to the page; the fixed out-of-scope reply goes into an info box.

    Args:
        target: where to write: an ``st.empty()`` placeholder or the ``st`` module itself.
        text: the answer text to show.
        result: the answer in the contract format, or ``None`` if the request failed.

    Returns:
        None. A declined answer (``refusal_reason == "not_in_corpus"``) is shown with
        ``target.info``; every other answer with ``target.markdown``.
    """
    if result and result.get("refusal_reason") == "not_in_corpus":
        target.info(text)
    else:
        target.markdown(text)
# --- end of addition: barissaka, CHUNKY-130 ---


def render_sources(result: dict) -> None:
    """Show the details under an answer: warnings, sources, timing and settings.

    Args:
        result: an answer in the contract format, from ``answer_local`` or ``answer_api``.

    Returns:
        None. Writes to the page: a warning for citations outside the retrieved set; for a
        refused answer or one without sources nothing more; otherwise a "Kaynaklar" box with
        the total time and one collapsed section per source, whose label is the source line
        (title, version date, pages, score if any) and whose body is the quoted provision
        (US-02 AC4, CHUNKY-179). The sections are open when the sidebar switch ``show_text``
        is on. Model, prompt, settings, token counts and the request id are not shown.
    """
    tm = result.get("timings", {})
    if result.get("unknown_citations"):
        st.warning(T["unknown_citations"].format(ids=", ".join(result["unknown_citations"])))
    # changed: CHUNKY-179 (US-02 AC4). was: the request id under a refused answer, and one collapsed
    # "Kullanılan parçalar" section with the source lines, the text only with the sidebar switch on,
    # token counts and the model, prompt and settings of the run. These are not for the user.
    if result.get("refused") or not result.get("sources"):
        return
    label = T["sources_label"].format(total=tm.get("total_s") or 0)
    if tm.get("retrieval_s") is not None:
        label += (T["sources_label_detail"].format(retr=tm["retrieval_s"], ttft=tm["first_token_s"])
                  if tm.get("first_token_s") else T["sources_label_detail_no_ttft"].format(retr=tm["retrieval_s"]))
    with st.container(border=True):
        st.caption(label)
        for s in result["sources"]:
            header = s.get("header", s.get("id"))
            line = (T["source_line"].format(header=header, score=s["score"]) if s.get("score") is not None
                    else T["source_line_noscore"].format(header=header))
            if s.get("version_date"):
                line += T["source_version"].format(date=s["version_date"])
            if s.get("pages"):
                p = s["pages"]
                line += T["source_pages"].format(pages=f"{p[0]}–{p[1]}" if p[0] != p[1] else p[0])
            if s.get("text"):
                with st.expander(line, expanded=show_text):
                    st.text(s["text"])
            else:
                st.markdown(line)


# In local mode bge-m3 is loaded on first open; if the index is missing, the user is told how to build it.
if not API_MODE:
    try:
        with st.spinner(T["spinner_loading"]):
            _pipeline()
    except UIError as e:
        st.error(str(e))
        st.stop()

# --- added: barissaka, CHUNKY-133 (US-11), sub-task CHUNKY-190 ---
# While a question is being answered, the question box and the buttons are disabled, so a
# second question cannot interrupt the first one. "pending" holds the question in work.
if "pending" not in st.session_state:
    st.session_state.pending = None
busy = st.session_state.pending is not None
# --- end of addition: barissaka, CHUNKY-133 ---

# Heading row: the question heading on the left, "Yeni Sohbet" on the right (US-04, visible with the sidebar closed)
# changed: barissaka, CHUNKY-200 (US-04 AC3). The row is in a keyed container, so the CSS above keeps it on screen.
col_title, col_new = st.container(key="heading_row").columns([6, 1], vertical_alignment="center")
with col_title:
    st.markdown(f"### {T['heading_icon']} {T['ask_heading']}")
with col_new:
    if st.button(T["new_chat"], icon=":material/add_comment:", type="primary", use_container_width=True,
                 disabled=busy):  # changed: barissaka, CHUNKY-133 (US-11). added: disabled=busy
        st.session_state.messages = []
        st.rerun()
# --- added: ekindenizozturk, CHUNKY-132 (EN-32), privacy notice under the heading ---
st.caption(T["privacy_notice"])
# --- end of addition: ekindenizozturk, CHUNKY-132 ---
# --- added: zehranur, CHUNKY-138 (US-05 AC1-AC3), the six texts with their official links and retrieval dates ---
# Shown on the main page, not in the sidebar: the sidebar is closed when the page opens.
st.caption(coverage_markdown(load_documents()))
# --- end of addition: zehranur, CHUNKY-138 ---
# --- added: CHUNKY-226 (US-12), session history for follow-ups and clarifying questions ---
def session_history(messages: list[dict]) -> list[dict]:
    """Return the earlier messages of the chat in the form ``chunky.answer.answer`` takes.

    Args:
        messages: ``st.session_state.messages`` without the question being answered now.

    Returns:
        list[dict]: ``role``/``content`` pairs, oldest first. Assistant messages without a result
        (errors) are left out, so their questions are not taken as answered turns.
    """
    return [{"role": m["role"], "content": m["content"]} for m in messages
            if m["role"] == "user" or m.get("result")]
# --- end of addition: CHUNKY-226 ---


# changed: barissaka, CHUNKY-205 (US-10 AC3). The example buttons are drawn only while the chat is
# empty: they disappear after the first question and come back after "Yeni Sohbet".
clicked = None
if not st.session_state.messages:
    cols = st.columns(len(T["examples"]))
    for c, ex in zip(cols, T["examples"]):
        if c.button(ex, use_container_width=True, disabled=busy):  # changed: barissaka, CHUNKY-133 (US-11). added: disabled=busy
            clicked = ex

# --- added: zehranur, CHUNKY-185 (US-07 AC2), "Tekrar dene" ---
def retry_question(question: str) -> None:
    """Send the same question again after a delay (callback of the "Tekrar dene" button).

    Runs before the page is drawn again: the delayed error message is removed (the user's
    question stays on screen, AC3) and the question is stored in ``pending``, so step 2 below
    answers it under the progress indicator, as for a newly typed question (CHUNKY-133).

    Args:
        question: the question of the delayed answer, as it was sent.

    Returns:
        None. Changes ``st.session_state.messages`` and ``st.session_state.pending``.
    """
    msgs = st.session_state.messages
    if msgs and msgs[-1].get("delayed"):
        msgs.pop()
    st.session_state.pending = {"question": question, "typed_chars": len(question)}
# --- end of addition: zehranur, CHUNKY-185 ---


last_message = st.session_state.messages[-1] if st.session_state.messages else None  # added: zehranur, CHUNKY-185
for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar=T["avatar_user"] if m["role"] == "user" else T["avatar_assistant"]):
        # --- added: zehranur, CHUNKY-185 (US-07) ---
        # An error stays a red error box after the page is drawn again (before, it became plain text).
        # Under the latest message only, a delayed answer also shows the delay notice and "Tekrar dene" (AC2).
        if m.get("error"):
            st.error(m["content"])
            if m.get("delayed") and m is last_message:
                st.warning(T["delay_notice"])
                st.button(T["retry"], key="retry", icon=":material/refresh:", disabled=busy,
                          on_click=retry_question, args=(m["question"],))
            continue
        # --- end of addition: zehranur, CHUNKY-185 ---
        show_answer(st, m["content"], m.get("result"))  # changed: barissaka, CHUNKY-130 (US-06). was: st.markdown(m["content"])
        if m.get("note"):  # added: zehranur, CHUNKY-163 (US-01 AC4). The question was cut to MAX_QUESTION_CHARS
            st.warning(m["note"])
        if m["role"] == "assistant" and m.get("result"):
            render_sources(m["result"])
            # added: CHUNKY-226 (US-12). The options of the last clarifying question are buttons that send the option.
            if m is st.session_state.messages[-1] and m["result"].get("clarifying") and not API_MODE:
                for i, option in enumerate(clarifying_options(m["content"])):
                    if st.button(option, key=f"clarify-option-{i}", disabled=busy):
                        clicked = option

# --- changed: barissaka, CHUNKY-133 (US-11), sub-task CHUNKY-190 ---
# was: the question was answered in the same run in which it was typed, with the question box
# still enabled; a second question sent during the wait stopped the first one without an answer.
# now: step 1 stores the question and reruns the page, so the box and the buttons are drawn
# disabled; step 2 answers it under the progress indicator; then the page is enabled again.
# changed: CHUNKY-179. was: st.chat_input(T["input_placeholder"], ...); the example question stayed in the
# empty box after the first question. Now it is shown only while the chat is empty (also after "Yeni Sohbet").
placeholder = "" if st.session_state.messages else T["input_placeholder"]
asked = st.chat_input(placeholder, disabled=busy) or clicked

if asked and not busy:  # step 1: take the question
    # --- changed: zehranur, CHUNKY-163 (US-01 AC4) ---
    # was: asked = asked.strip(); a blank message was silently dropped, without telling the user.
    # now: logic.check_question strips the text; a blank one is not sent and the user is asked to type a question.
    question, note = check_question(asked)
    if question is None:
        st.warning(T["empty_question"])
    else:
        # changed: zehranur, CHUNKY-222 (US-13). The user sees the question as typed; it is masked only where
        # it leaves the open chat: before it is sent (step 2) and before it is logged (write_turn).
        # was (ekindenizozturk, CHUNKY-132, EN-32): question = mask_personal_data(question), so the question was
        # also shown masked. US-08 AC4 allows personal data inside the open chat, not beyond it.
        user_message = {"role": "user", "content": question}
        if note:  # longer than MAX_QUESTION_CHARS: cut; the warning is kept with the message, so it outlives st.rerun()
            user_message["note"] = T["input_too_long"].format(n=len(asked.strip()), max=MAX_QUESTION_CHARS)
        st.session_state.messages.append(user_message)
        st.session_state.pending = {"question": question, "typed_chars": len(asked.strip())}
        st.rerun()
    # --- end of change: zehranur, CHUNKY-163 ---

if busy:  # step 2: answer the stored question
    question = st.session_state.pending["question"]
    # removed: zehranur, CHUNKY-163 (US-01 AC4). The "input_too_long" warning was drawn here and
    # disappeared at the st.rerun() below; it is now stored with the user message and drawn with it.
    with st.chat_message("assistant", avatar=T["avatar_assistant"]):
        box = st.empty()
        result = None
        failure: dict = {}  # added: zehranur, CHUNKY-185 (US-07). Filled when the answer fails
        try:
            history = session_history(st.session_state.messages[:-1])  # added: CHUNKY-226 (US-12)
            # added: zehranur, CHUNKY-222 (US-13). Only the masked question is sent (EN-32: the model provider and
            # the /ask service receive only masked text); answer.py also masks the question and the history again.
            sent = mask_personal_data(question)
            result = answer_api(sent, opts) if API_MODE else answer_local(sent, history)  # changed: CHUNKY-222. was: (question, ...)
            text = result["answer"]
            if result.get("refused") and result.get("refusal_reason") not in (None, "not_in_corpus"):
                text = T["refusal"].get(result["refusal_reason"], result["answer"])
            if result.get("question") and result["question"] != sent:  # changed: CHUNKY-222. was: != question
                st.caption(T["interpreted_as"].format(q=result["question"]))
            show_answer(box, text, result)  # changed: barissaka, CHUNKY-130 (US-06). was: box.markdown(text)
        # --- changed: zehranur, CHUNKY-185 (US-07) ---
        # DelayError must come before UIError (it is a subclass). The failure is stored with the message,
        # so that the error box, the delay notice and "Tekrar dene" are drawn again after st.rerun().
        except DelayError as e:  # no answer within the time limit (AC2)
            text = str(e)
            box.error(text)
            failure = {"error": True, "delayed": True, "question": question}
        except UIError as e:
            text = str(e)
            box.error(text)
            failure = {"error": True}
        except Exception as e:  # unexpected error: Turkish message to the user, class name to the terminal (AC4)
            # was: print(f"... {type(e).__name__}: {e}") and T["err_generic"].format(code=type(e).__name__)
            # str(e) is no longer printed (it may hold the question, US-08) and the name is no longer shown.
            print(f"[app] unexpected error: {type(e).__name__}", flush=True)
            text = T["err_generic"]
            box.error(text)
            failure = {"error": True}
        # --- end of change: zehranur, CHUNKY-185 ---
        if result:
            render_sources(result)
    # --- added: zehranur, CHUNKY-222 (US-13), interaction log ---
    # One line per turn, written after the answer or the error is shown. write_turn masks the
    # question and the answer again (ID and plate numbers, AD-10) and writes no session or user id.
    # A log failure must not break the chat, so only the error class goes to the terminal.
    try:
        if failure:
            outcome = "error"
            error_type = "timeout" if failure.get("delayed") else "error"
        else:
            outcome = "declined" if result.get("refused") else "answered"
            error_type = None
        write_turn(
            question,
            outcome,
            answer=None if failure else text,
            # The article IDs named in the answer; result["sources"] holds only cited articles that were retrieved.
            articles=[] if failure else [s["id"] for s in result.get("sources", []) if s.get("id")],
            seconds=None if failure else (result.get("timings") or {}).get("total_s"),
            error_type=error_type,
            clarifying=bool(result and result.get("clarifying")),
        )
    except Exception as e:  # noqa: BLE001
        print(f"[app] interaction log not written: {type(e).__name__}", flush=True)
    # --- end of addition: zehranur, CHUNKY-222 ---
    # changed: zehranur, CHUNKY-185 (US-07). was: {"role": "assistant", "content": text, "result": result}
    # An error message keeps result = None, so session_history (US-12) still leaves it out.
    st.session_state.messages.append({"role": "assistant", "content": text, "result": result, **failure})
    st.session_state.pending = None
    st.rerun()  # draw the page again with the question box and the buttons enabled
# --- end of change: barissaka, CHUNKY-133 ---
