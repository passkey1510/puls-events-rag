# Project 9 — Systeme RAG pour Puls-Events

## Contexte

POC d'un chatbot intelligent pour **Puls-Events**, capable de repondre aux questions des utilisateurs sur les evenements culturels a Paris, en s'appuyant sur un systeme **RAG (Retrieval-Augmented Generation)**.

## Architecture

```
Utilisateur
    │
    ▼
┌──────────────┐     ┌─────────────────────┐     ┌──────────────┐
│  FastAPI      │────▶│  LangChain (LCEL)   │────▶│  Mistral AI  │
│  /ask         │     │  Orchestration      │     │  LLM (API)   │
│  /rebuild     │     │                     │     └──────────────┘
│  /health      │     │  1. Retriever       │
└──────────────┘     │  2. Prompt template  │
                      │  3. LLM call        │
                      │  4. Parse response   │
                      │                     │
                      │        ▲            │
                      │        │            │
                      │  ┌─────┴──────┐     │
                      │  │   FAISS    │     │
                      │  │  498 docs  │     │
                      │  └────────────┘     │
                      └─────────────────────┘
```

## Stack technique

| Composant | Technologie | Role |
|-----------|-------------|------|
| Orchestration RAG | **LangChain** (LCEL) | Connecte retriever, prompt et LLM |
| LLM | **Mistral** (`mistral-small-latest`) | Generation de reponses en francais |
| Base vectorielle | **FAISS** (`faiss-cpu`) | Recherche semantique sur les evenements |
| Embeddings | **paraphrase-multilingual-MiniLM-L12-v2** | Vectorisation multilangue (384 dims) |
| API | **FastAPI** | REST API avec Swagger UI |
| Donnees | **Open Agenda API** (OpenDataSoft) | Evenements culturels a Paris |
| Evaluation | **Ragas** | Metriques de qualite du RAG |
| Conteneurisation | **Docker** | Deploiement local reproductible |

## Installation et lancement

### Prerequis

- Python >= 3.10
- Cle API Mistral (https://console.mistral.ai/)

### Installation locale

```bash
cd project-9

# Creer l'environnement
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configurer la cle API
cp .env.example .env
# Editer .env avec votre cle MISTRAL_API_KEY

# Recuperer les evenements et construire l'index
python -m scripts.fetch_events
python -m scripts.build_index

# Lancer l'API
uvicorn app.main:app --port 8000
```

### Avec Docker

```bash
cp .env.example .env
# Editer .env avec votre cle MISTRAL_API_KEY

docker compose up --build
```

### Acceder a l'API

- Swagger UI : http://localhost:8000/docs
- Health check : http://localhost:8000/health

## Endpoints API

| Methode | Route | Description |
|---------|-------|-------------|
| GET | `/health` | Etat du systeme (index charge, nombre de documents) |
| POST | `/ask` | Poser une question → reponse augmentee avec sources |
| POST | `/rebuild` | Re-fetcher les evenements et reconstruire l'index |
| GET | `/docs` | Documentation Swagger interactive |

### Exemple d'utilisation

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Quels concerts de jazz sont prevus a Paris ?"}'
```

## Pipeline de donnees

1. **Fetch** : `scripts/fetch_events.py` recupere les evenements depuis l'API Open Agenda (Paris, < 1 an)
2. **Nettoyage** : suppression HTML, deduplication par UID, gestion des champs manquants
3. **Indexation** : `scripts/build_index.py` vectorise chaque evenement et construit l'index FAISS
4. **Recherche** : a chaque question, FAISS retourne les 5 evenements les plus similaires
5. **Generation** : Mistral genere une reponse en francais basee sur les evenements recuperes

## Choix techniques

### Pourquoi FAISS ?
- Open-source (Meta), rapide, fonctionne en local
- `IndexFlatL2` (recherche exacte) — suffisant pour ~500 documents
- Pas besoin de serveur externe (vs Pinecone, Weaviate)

### Pourquoi cet embedding model ?
- `paraphrase-multilingual-MiniLM-L12-v2` — gratuit, local, supporte le francais
- 384 dimensions — compact et rapide
- Alternative envisagee : `mistral-embed` (meilleure qualite mais payant et necessite une connexion)

### Pourquoi k=5 ?
- Bon compromis entre couverture (assez de contexte) et bruit (pas trop de documents non pertinents)
- Le prompt injecte les 5 documents, Mistral selectionne les plus pertinents dans sa reponse

### Pourquoi pas de chunking ?
- Les evenements sont des textes courts (50-100 tokens chacun)
- Decouper perdrait la coherence semantique d'un evenement
- Un evenement = un document = un vecteur

## Tests

```bash
# Tests unitaires (pytest)
python -m pytest tests/test_api.py tests/test_indexing.py -v

# Tests fonctionnels (API en cours d'execution)
python tests/api_test.py

# Evaluation Ragas
python tests/evaluate_rag.py
```

## Structure du projet

```
project-9/
├── app/
│   ├── main.py              # FastAPI (endpoints)
│   ├── config.py             # Configuration
│   ├── schemas.py            # Modeles Pydantic
│   └── rag/
│       ├── chain.py          # LangChain LCEL chain
│       ├── embeddings.py     # Modele d'embeddings
│       ├── prompts.py        # Template de prompt
│       └── vectorstore.py    # FAISS build / load
├── scripts/
│   ├── fetch_events.py       # Recuperation Open Agenda
│   └── build_index.py        # Construction de l'index
├── data/
│   ├── test_set.json         # Jeu de test annote (15 Q/A)
│   ├── events_raw.json       # Donnees brutes (gitignore)
│   └── events_processed.json # Donnees nettoyees (gitignore)
├── index/                    # Index FAISS (gitignore)
├── tests/
│   ├── test_api.py           # Tests unitaires API
│   ├── test_indexing.py      # Tests unitaires indexation
│   ├── api_test.py           # Tests fonctionnels
│   └── evaluate_rag.py       # Evaluation Ragas
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Limites et perspectives

### Limites actuelles
- Pas d'historique de conversation (POC)
- Donnees limitees a Paris (une seule zone geographique)
- Dependance a l'API Mistral (necessite une connexion internet)
- Pas de filtrage par date dans le retriever (la recherche est purement semantique)

### Perspectives d'amelioration
- Ajouter un filtre temporel (metadata filtering dans FAISS)
- Deployer sur un serveur cloud pour un acces permanent
- Ajouter un historique de conversation (ConversationBufferMemory)
- Utiliser un embedding model plus performant (mistral-embed)
- Ajouter un cache de reponses pour les questions frequentes
- Monitoring des requetes et des performances en production
