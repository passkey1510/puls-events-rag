import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Mistral
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_MODEL = "mistral-small-latest"

# Embeddings
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# FAISS
INDEX_DIR = BASE_DIR / "index"
RETRIEVER_K = 5

# Data
DATA_DIR = BASE_DIR / "data"
EVENTS_RAW_PATH = DATA_DIR / "events_raw.json"
EVENTS_PROCESSED_PATH = DATA_DIR / "events_processed.json"
TEST_SET_PATH = DATA_DIR / "test_set.json"

# Open Agenda API
OPEN_AGENDA_BASE_URL = "https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/evenements-publics-openagenda/records"
OPEN_AGENDA_CITY = os.getenv("OPEN_AGENDA_CITY", "Paris")
OPEN_AGENDA_LIMIT = int(os.getenv("OPEN_AGENDA_LIMIT", "500"))

# API
API_HOST = "0.0.0.0"
API_PORT = 8000
