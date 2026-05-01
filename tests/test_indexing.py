import json
import tempfile
from pathlib import Path

import pytest
from langchain_core.documents import Document


@pytest.fixture
def sample_events_file(tmp_path):
    events = [
        {
            "title": "Festival de Jazz de Paris",
            "description": "Un festival de jazz au coeur de Paris avec des artistes internationaux.",
            "daterange": "Du 15 au 20 juin 2025",
            "location_name": "Parc de la Villette",
            "location_address": "211 Avenue Jean Jaures",
            "location_city": "Paris",
            "location_postalcode": "75019",
            "keywords": "jazz, musique, festival",
            "conditions": "Entree libre",
            "url": "https://example.com/jazz",
            "uid": "event-001",
            "location_region": "",
            "date_start": "",
            "date_end": "",
            "category": "",
        },
        {
            "title": "Exposition Monet au Grand Palais",
            "description": "Retrospective des oeuvres de Claude Monet.",
            "daterange": "Du 1er mars au 30 juillet 2025",
            "location_name": "Grand Palais",
            "location_address": "3 Avenue du General Eisenhower",
            "location_city": "Paris",
            "location_postalcode": "75008",
            "keywords": "art, peinture, impressionnisme",
            "conditions": "15 EUR",
            "url": "https://example.com/monet",
            "uid": "event-002",
            "location_region": "",
            "date_start": "",
            "date_end": "",
            "category": "",
        },
        {
            "title": "Theatre: Le Malade Imaginaire",
            "description": "La celebre piece de Moliere revisitee.",
            "daterange": "Les samedis de mai 2025",
            "location_name": "Comedie-Francaise",
            "location_address": "Place Colette",
            "location_city": "Paris",
            "location_postalcode": "75001",
            "keywords": "theatre, moliere, classique",
            "conditions": "A partir de 10 EUR",
            "url": "https://example.com/moliere",
            "uid": "event-003",
            "location_region": "",
            "date_start": "",
            "date_end": "",
            "category": "",
        },
    ]
    path = tmp_path / "events_processed.json"
    with open(path, "w") as f:
        json.dump(events, f)
    return path


def test_build_documents(sample_events_file):
    from app.rag.vectorstore import build_documents

    docs = build_documents(sample_events_file)
    assert len(docs) == 3
    assert all(isinstance(d, Document) for d in docs)
    assert "Jazz" in docs[0].page_content
    assert docs[0].metadata["title"] == "Festival de Jazz de Paris"


def test_index_build_and_load(sample_events_file, tmp_path):
    from app.rag.embeddings import get_embeddings
    from langchain_community.vectorstores import FAISS
    from app.rag.vectorstore import build_documents

    docs = build_documents(sample_events_file)
    embeddings = get_embeddings()
    vs = FAISS.from_documents(docs, embeddings)

    assert vs.index.ntotal == 3

    # Save and reload
    save_path = str(tmp_path / "test_index")
    vs.save_local(save_path)

    vs2 = FAISS.load_local(save_path, embeddings, allow_dangerous_deserialization=True)
    assert vs2.index.ntotal == 3


def test_similarity_search(sample_events_file):
    from app.rag.embeddings import get_embeddings
    from langchain_community.vectorstores import FAISS
    from app.rag.vectorstore import build_documents

    docs = build_documents(sample_events_file)
    embeddings = get_embeddings()
    vs = FAISS.from_documents(docs, embeddings)

    results = vs.similarity_search("concert de jazz", k=2)
    assert len(results) == 2
    assert "Jazz" in results[0].page_content


def test_all_events_indexed(sample_events_file):
    from app.rag.embeddings import get_embeddings
    from langchain_community.vectorstores import FAISS
    from app.rag.vectorstore import build_documents

    docs = build_documents(sample_events_file)
    embeddings = get_embeddings()
    vs = FAISS.from_documents(docs, embeddings)

    assert vs.index.ntotal == len(docs)
