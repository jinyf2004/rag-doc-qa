"""CLI: ask a question against the indexed documents."""
import argparse
import logging

import config
from ingest import build_index
from llm import ask
from retriever import TfidfIndex


def parse_args():
    parser = argparse.ArgumentParser(description="Ask a question against the indexed documents.")
    parser.add_argument("question", help="Question text (English works best)")
    parser.add_argument("--top-k", type=int, default=config.TOP_K,
                        help="Number of chunks to retrieve")
    return parser.parse_args()


def load_or_build_index():
    if config.INDEX_PATH.exists():
        return TfidfIndex.load(config.INDEX_PATH)
    logging.info("No index found, building from %s", config.DOCS_DIR)
    return build_index()


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = parse_args()
    try:
        index = load_or_build_index()
        result = ask(args.question, index, top_k=args.top_k)
        print(f"\nQ: {result['question']}")
        print(f"\nA ({result['provider']}):\n{result['answer']}\n")
        print("Sources:")
        for i, src in enumerate(result["sources"], 1):
            print(f"  [{i}] {src['source']} (score {src['score']})")
    except Exception:
        logging.exception("Failed to answer question")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
