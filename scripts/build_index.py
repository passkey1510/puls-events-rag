"""Build the FAISS index from processed events data."""

from app.rag.vectorstore import build_index, build_documents
from app.config import EVENTS_PROCESSED_PATH


def main():
    print("Building FAISS index ...")
    docs = build_documents()
    print(f"  {len(docs)} documents prepared from {EVENTS_PROCESSED_PATH}")

    vectorstore = build_index()
    print(f"  Index built: {vectorstore.index.ntotal} vectors")
    print("  Index saved to index/")


if __name__ == "__main__":
    main()
