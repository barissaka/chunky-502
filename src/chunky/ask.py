"""Ask from the command line, with or without the language model.

  python -m chunky.ask --sample --no-llm        the 3 sample questions on the small fixture (data/sample/)
  python -m chunky.ask --no-llm "<question>"    full index: the retrieved articles and the prompt, no model call
  python -m chunky.ask "<question>"             full index and the language model

--no-llm stops just before the model call. Retrieval and the prompt come from chunky.answer.prepare_request, the
function the chat page uses. The sample needs only requirements-sample.txt; the other two need the full setup.
"""

import argparse
import sys

from chunky.answer import answer, prepare_request
from chunky.index import load_config


def format_request(request):
    """Text of one --no-llm result: the retrieved articles with their scores, then the prompt.

    Args:
        request (dict): the result of prepare_request.

    Returns:
        str: the printable text.
    """
    added = set(request["added"])
    lines = ["Retrieved articles (score = dense similarity + sparse weight x lexical match):"]
    for rank, (score, c) in enumerate((h for h in request["hits"] if h[1]["chunk_id"] not in added), 1):
        lines.append(f"  {rank}. {score:.4f}  {c['chunk_id']:<12} {c['article_heading'] or c['article_label']}")
    if added:
        lines.append("Added because a retrieved article refers to them (no score): " + ", ".join(request["added"]))
    lines.append("\nPrompt that would be sent to the language model:")
    for m in request["messages"]:
        lines.append(f"----- {m['role']} -----\n{m['content']}")
    lines.append("----- end of prompt -----")
    return "\n".join(lines)


def run_sample(cfg):
    """Build the sample store, run its questions and compare the first article with the expected one.

    Args:
        cfg (dict): config/rag.yaml.

    Returns:
        bool: True if every question retrieved its expected article first.
    """
    from chunky import sample

    index, embedder, questions = sample.build_store()
    print(f"Sample vector store built: {len(index[2])} articles in {sample.STORE}")
    summary = []
    for q in questions:
        request = prepare_request(q["question"], embedder, index, cfg)
        first = request["hits"][0][1]["chunk_id"]
        summary.append((q["id"], q["expected_first"], first))
        print(f"\n{'=' * 100}\n{q['id']}: {q['question']}\n")
        print(format_request(request))
    print(f"\n{'=' * 100}\nSummary (the language model was not called)")
    for qid, expected, first in summary:
        print(f"  {qid}: expected first {expected}, retrieved first {first}: {'OK' if first == expected else 'DIFFERENT'}")
    return all(expected == first for _, expected, first in summary)


def main(argv=None):
    """Command line entry point; returns the exit code."""
    parser = argparse.ArgumentParser(prog="python -m chunky.ask", description="Ask Chunky from the command line.")
    parser.add_argument("question", nargs="?", help="a question in Turkish")
    parser.add_argument("--no-llm", action="store_true", help="show the retrieved articles and the prompt; call no model")
    parser.add_argument("--sample", action="store_true", help="run the 3 sample questions on the fixture in data/sample/")
    args = parser.parse_args(argv)
    if args.sample and (args.question or not args.no_llm):
        parser.error("use --sample as: python -m chunky.ask --sample --no-llm (it runs its own 3 questions)")
    if not args.sample and not (args.question or "").strip():
        parser.error('give a question, for example: python -m chunky.ask --no-llm "Hız sınırları nedir?"')
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # Turkish characters on a Windows console

    cfg = load_config()
    if args.sample:
        return 0 if run_sample(cfg) else 1

    from chunky.index import Embedder, load_index

    index = load_index()
    embedder = Embedder(cfg["embedding"]["model"], cfg["embedding"]["revision"], cfg["embedding"]["max_tokens"])
    if args.no_llm:
        print(format_request(prepare_request(args.question, embedder, index, cfg)))
    else:
        result = answer(args.question, embedder, index, cfg)
        print(result["answer"])
        print("\nSources:", *(result["sources"] or ["none"]), sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
