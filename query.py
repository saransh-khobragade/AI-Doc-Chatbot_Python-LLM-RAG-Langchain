import argparse
import sys

import config
from rag import build_rag_chain, get_vector_store


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ask a question about your ingested documents.")
    parser.add_argument("question", help="The question to ask")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print retrieved chunk previews for debugging",
    )
    return parser.parse_args()


def format_source(metadata: dict) -> str:
    source = metadata.get("source", "unknown")
    page = metadata.get("page", 0)
    if page and page > 0:
        return f"{source} (page {page})"
    return source


def main() -> None:
    args = parse_args()

    try:
        config.validate_api_keys()
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    vector_store = get_vector_store()
    if not config.CHROMA_PERSIST_DIR.exists() or not any(config.CHROMA_PERSIST_DIR.iterdir()):
        print(
            "No documents indexed. Run `python ingest.py` first.",
            file=sys.stderr,
        )
        sys.exit(1)

    retriever = vector_store.as_retriever(search_kwargs={"k": config.RETRIEVAL_K})
    retrieved_docs = retriever.invoke(args.question)

    if args.verbose:
        print("Retrieved chunks:\n")
        for i, doc in enumerate(retrieved_docs, start=1):
            preview = doc.page_content[:200].replace("\n", " ")
            print(f"[{i}] {format_source(doc.metadata)}")
            print(f"    {preview}...\n")

    chain = build_rag_chain(retriever)
    answer = chain.invoke(args.question)

    seen_sources: set[str] = set()
    source_lines: list[str] = []
    for doc in retrieved_docs:
        line = format_source(doc.metadata)
        if line not in seen_sources:
            seen_sources.add(line)
            source_lines.append(line)

    print("Answer:")
    print(answer)
    print("\nSources:")
    for line in source_lines:
        print(f"- {line}")


if __name__ == "__main__":
    main()
