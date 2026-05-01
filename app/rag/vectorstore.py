import json
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from app.config import INDEX_DIR, EVENTS_PROCESSED_PATH
from app.rag.embeddings import get_embeddings


def build_documents(events_path: Path | None = None) -> list[Document]:
    path = events_path or EVENTS_PROCESSED_PATH
    with open(path) as f:
        events = json.load(f)

    documents = []
    for event in events:
        text_parts = []
        if event.get("title"):
            text_parts.append(f"Titre: {event['title']}")
        if event.get("description"):
            text_parts.append(f"Description: {event['description']}")
        if event.get("daterange"):
            text_parts.append(f"Date: {event['daterange']}")

        location_parts = [
            event.get("location_name", ""),
            event.get("location_address", ""),
            event.get("location_city", ""),
            event.get("location_postalcode", ""),
        ]
        location = ", ".join(p for p in location_parts if p)
        if location:
            text_parts.append(f"Lieu: {location}")

        if event.get("category"):
            text_parts.append(f"Categorie: {event['category']}")
        if event.get("keywords"):
            text_parts.append(f"Mots-cles: {event['keywords']}")
        if event.get("conditions"):
            text_parts.append(f"Conditions: {event['conditions']}")
        if event.get("url"):
            text_parts.append(f"URL: {event['url']}")

        page_content = "\n".join(text_parts)
        if not page_content.strip():
            continue

        metadata = {
            "title": event.get("title", ""),
            "city": event.get("location_city", ""),
            "url": event.get("url", ""),
            "category": event.get("category", ""),
            "daterange": event.get("daterange", ""),
        }
        documents.append(Document(page_content=page_content, metadata=metadata))

    return documents


def build_index(events_path: Path | None = None) -> FAISS:
    documents = build_documents(events_path)
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(documents, embeddings)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(INDEX_DIR))
    return vectorstore


def load_index() -> FAISS:
    embeddings = get_embeddings()
    return FAISS.load_local(
        str(INDEX_DIR), embeddings, allow_dangerous_deserialization=True
    )
