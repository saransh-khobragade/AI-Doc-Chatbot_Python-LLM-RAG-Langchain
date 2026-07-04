import argparse
import shutil
import sys

from langchain_text_splitters import RecursiveCharacterTextSplitter

import config
from loaders import load_documents
from rag import get_vector_store


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest documents into the vector store.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the existing vector store and re-index all documents.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    try:
        config.validate_api_keys()
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.reset and config.CHROMA_PERSIST_DIR.exists():
        shutil.rmtree(config.CHROMA_PERSIST_DIR)
        print(f"Deleted existing vector store at {config.CHROMA_PERSIST_DIR}")

    documents = load_documents(config.DOCS_DIR)
    if not documents:
        sys.exit(0)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(documents)

    config.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
    vector_store = get_vector_store()
    vector_store.add_documents(chunks)

    sources = {doc.metadata.get("source", "unknown") for doc in documents}
    print(f"Files processed: {len(sources)}")
    for name in sorted(sources):
        print(f"  - {name}")
    print(f"Chunks created: {len(chunks)}")
    print(f"Vector store saved to {config.CHROMA_PERSIST_DIR}")


if __name__ == "__main__":
    main()
