---
marp: true
theme: uncover
paginate: true
html: true
style: |
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
  section {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #fafafa;
    color: #333;
    padding: 30px 50px 20px;
    font-size: 28px;
  }
  h1 {
    color: #0066cc;
    font-weight: 700;
    font-size: 1.5em;
    border-bottom: 3px solid #0066cc;
    padding-bottom: 8px;
    margin-bottom: 15px;
  }
  h2 { color: #0066cc; font-weight: 600; }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.7em;
    margin: 10px 0;
  }
  th {
    background: #0066cc;
    color: white;
    padding: 8px 12px;
    text-align: left;
  }
  td {
    padding: 6px 12px;
    border-bottom: 1px solid #ddd;
  }
  tr:nth-child(even) { background: #f5f5f5; }
  strong { color: #0066cc; }
  code {
    background: #e8f4fc;
    color: #0066cc;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.9em;
  }
  ul, ol { font-size: 0.95em; line-height: 1.6; }
  li { margin: 8px 0; }
  section.compact {
    font-size: 22px;
    padding: 20px 40px 15px;
  }
  section.compact h1 { font-size: 1.3em; padding-bottom: 5px; margin-bottom: 10px; }
  section.compact h2 { font-size: 1em; margin: 6px 0; }
  section.compact ul, section.compact ol { line-height: 1.4; }
  section.compact li { margin: 4px 0; }
  section.compact table { font-size: 0.65em; margin: 6px 0; }
  section.compact pre { font-size: 0.65em; padding: 8px; margin: 6px 0; }
  section.compact .mermaid { font-size: 0.75em; }
  img { border-radius: 4px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
  section.title {
    background: linear-gradient(135deg, #0066cc 0%, #004499 100%);
    color: white;
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  section.title h1 { color: white; border: none; font-size: 2.4em; }
  section.title h2 { color: rgba(255,255,255,0.9); font-weight: 400; }
  section.title p { color: rgba(255,255,255,0.8); }
  section.title strong { color: #ffcc00; }
  footer { color: #999; font-size: 0.6em; }
---

<!-- _class: title -->

<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
  mermaid.initialize({ startOnLoad: true, theme: 'default', securityLevel: 'loose' });
  // Re-render when slide changes (Marp loads all slides at once but mermaid needs explicit init)
  window.addEventListener('load', () => mermaid.run());
</script>

# Puls-Events RAG
## Assistant intelligent pour evenements culturels

**Projet 9 — Data Scientist**

---

# Contexte & Objectif

**Client** : Puls-Events — plateforme d'evenements culturels
**Demande** : POC d'un chatbot intelligent capable de repondre aux questions des utilisateurs sur les evenements a venir

| Element | Detail |
|---------|--------|
| Source de donnees | API Open Agenda (OpenDataSoft) |
| Zone geographique | Paris |
| Periode | Evenements de moins d'un an |
| Approche | RAG (Retrieval-Augmented Generation) |
| Livrable | API REST conteneurisee + demo live |

**Pourquoi un RAG ?** Un LLM seul (Mistral) ne connait pas les evenements en cours. Le RAG lui injecte les donnees recentes a chaque question.

---

<!-- _class: compact -->

# Qu'est-ce qu'un systeme RAG ?

## Retrieval-Augmented Generation

<div class="mermaid">
flowchart TB
    Q[Question utilisateur] --> R[1. Retrieval - FAISS]
    R --> DB[(Base vectorielle<br/>498 evenements)]
    DB --> R
    R -->|Top 5 evenements| G[2. Generation - Mistral]
    G --> A[Reponse en francais]
    style R fill:#e8f4fc,stroke:#0066cc
    style G fill:#fff4e6,stroke:#cc6600
    style DB fill:#f0f0f0,stroke:#666
</div>

**Difference avec un LLM seul** : le RAG s'appuie sur des donnees a jour, evite les hallucinations, et cite les sources.

---

# Architecture Technique

<div class="mermaid">
flowchart LR
    U[Utilisateur] --> F[FastAPI<br/>/ask /rebuild /health]
    F --> LC[LangChain LCEL]
    LC -->|1. retrieve| FAISS[(FAISS<br/>498 docs)]
    FAISS -->|top 5| LC
    LC -->|2. prompt| M[Mistral API]
    M -->|3. answer| LC
    LC --> F
    F --> U
    style F fill:#e8f4fc,stroke:#0066cc
    style LC fill:#fff4e6,stroke:#cc6600
    style FAISS fill:#f0f0f0,stroke:#666
    style M fill:#e6ffe6,stroke:#009900
</div>

---

# Stack Technique

| Composant | Technologie | Role |
|-----------|-------------|------|
| Orchestration | **LangChain** (LCEL) | Connecte retriever, prompt, LLM |
| LLM | **Mistral** (`mistral-small-latest`) | Generation de reponses |
| Base vectorielle | **FAISS** (CPU) | Recherche semantique |
| Embeddings | **paraphrase-multilingual-MiniLM-L12-v2** | Vectorisation (384 dims) |
| API | **FastAPI** | REST + Swagger UI auto |
| Conteneurisation | **Docker** | Deploiement local |
| Donnees | **Open Agenda API** | 498 evenements Paris |
| Evaluation | **Ragas** | Metriques de qualite RAG |

---

# Pipeline de Donnees

## De l'API Open Agenda a l'index FAISS

```
1. Fetch       → API Open Agenda (Paris, < 1 an)
2. Nettoyage   → Suppression HTML, deduplication par UID
3. Structuration → Format texte unifie par evenement
4. Embedding   → Vectorisation (384 dims par evenement)
5. Indexation  → FAISS IndexFlatL2
```

**Resultat** : 498 evenements indexes, prets a etre recherches semantiquement.

**Pourquoi pas de chunking ?** Les evenements sont courts (50-100 tokens). Un evenement = un document = un vecteur. Decouper perdrait la coherence semantique.

---

# Choix de l'Embedding Model

## paraphrase-multilingual-MiniLM-L12-v2

| Critere | Choix retenu | Alternative envisagee |
|---------|-------------|----------------------|
| Modele | sentence-transformers (HuggingFace) | mistral-embed (API) |
| Cout | **Gratuit** | Payant (par token) |
| Execution | **Local** (offline) | Necessite connexion |
| Multilangue | **Oui** (FR, EN, ...) | Oui |
| Dimensions | 384 | 1024 (plus precis) |

**Pourquoi ce choix** : un POC doit etre demontrable hors ligne. La qualite est suffisante pour une recherche semantique sur 500 evenements.

---

# FAISS : la Base Vectorielle

## Indexation et recherche

| Caracteristique | Valeur |
|-----------------|--------|
| Type d'index | `IndexFlatL2` (brute-force exact) |
| Nombre de vecteurs | 498 |
| Dimensions par vecteur | 384 |
| Taille de l'index | ~1.5 MB |
| Latence de recherche | < 1 ms |

**Pourquoi pas un index approximatif (IVF, HNSW) ?** A 500 documents, la recherche exacte est instantanee. Pas besoin d'optimisation prematuree.

**Pourquoi FAISS ?** Open-source (Meta), local, pas de serveur externe. Alternative consideree : Chroma, Pinecone.

---

<!-- _class: compact -->

# La Chaine RAG (LangChain LCEL)

```python
chain = (
    {"context": retriever | format_docs,
     "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

## Etapes :
1. **retriever** → recherche les 5 evenements les plus similaires (FAISS)
2. **format_docs** → concatene les 5 evenements en texte structure
3. **prompt** → injecte contexte + question dans un template francais
4. **llm** → Mistral genere la reponse
5. **StrOutputParser** → extrait le texte

**Pas d'historique de conversation** dans le POC (volontaire — simplicite).

---

# API REST

| Endpoint | Methode | Description |
|----------|---------|-------------|
| `/health` | GET | Etat (index charge, nb documents) |
| `/ask` | POST | Question → Reponse RAG + sources |
| `/rebuild` | POST | Re-fetch + re-index a la demande |
| `/docs` | GET | Swagger UI auto-generee |

## Caracteristiques :
- Pydantic pour la validation (questions vides, format)
- Lifespan FastAPI : index charge une fois au demarrage
- Erreur 503 si l'index n'est pas charge
- Sources retournees pour chaque reponse (titre + URL)

---

# Demo Live

## Scenarios prepares :

1. **Question concrete** : "Quels concerts de jazz sont prevus a Paris ?"
   → Reponse avec lieu, date, prix, artistes

2. **Question audience** : "Que faire avec des enfants a Paris ?"
   → Selection d'evenements adaptes aux familles

3. **Cas negatif** : "Y a-t-il des evenements de surf a Paris ?"
   → Le systeme dit "non" honnetement (anti-hallucination)

**Acces** : Swagger UI sur http://localhost:8000/docs

---

<!-- _class: compact -->

# Tests & Evaluation

## Tests automatises

| Type | Fichier | Couverture |
|------|---------|------------|
| Tests unitaires API | `tests/test_api.py` | Health, validation, endpoints (5 tests) |
| Tests indexation | `tests/test_indexing.py` | Build, save/load, search (4 tests) |
| Tests fonctionnels | `tests/api_test.py` | Scenarios end-to-end (6 tests) |

**Total : 15 tests passants**

## Evaluation Ragas — 15 questions, 2 metriques

| Metrique | Score | Interpretation |
|----------|-------|----------------|
| **Faithfulness** | **0.78** | 78% des affirmations sont supportees par les sources |
| **Context Precision** | **0.48** | 48% des documents recuperes sont pertinents |

- Faithfulness eleve → Mistral hallucine peu, reste fidele aux contextes
- Context Precision moyenne → confirme la limite de la recherche semantique pure (justifie le mode hybride en v2)

---

<!-- _class: compact -->

# Limites & Perspectives

## Limites actuelles

- **Recherche purement semantique** : la date n'est qu'un texte parmi d'autres. La requete "ce weekend" matche les evenements semantiquement proches du mot "weekend", pas forcement ceux dont la **date** est ce weekend.
- Pas d'historique de conversation (volontaire — POC)
- Donnees figees (rebuild manuel)
- Dependance a Mistral API

## Perspective cle pour la v2 : mode hybride

1. **Parser la question** en partie semantique (theme) + partie structuree (date, lieu)
2. **Filtrage SQL/metadata** sur la partie structuree
3. **Recherche semantique** sur le sous-ensemble filtre

→ "Self-querying retriever" dans LangChain — le LLM extrait les filtres structures.

## Autres ameliorations

| Amelioration | Benefice |
|--------------|----------|
| **Reranker** (cross-encoder) | Re-classer les top-20 → top-5, ameliore la precision |
| ConversationBufferMemory | Multi-tours |
| Mistral-embed | Meilleure qualite |
| Cache de reponses | Reduction des couts |
| Monitoring en production | Detection de derive |
| Multi-villes | Couverture nationale |

---

# Synthese

| Critere | Implementation |
|---------|---------------|
| Donnees | 498 evenements Open Agenda (Paris) |
| Vectorisation | MiniLM multilangue 384 dims, FAISS |
| LLM | Mistral `small-latest` via API |
| Orchestration | LangChain LCEL chain |
| API | FastAPI + Swagger UI (3 endpoints) |
| Tests | 15 tests automatises (pytest + functional) |
| Evaluation | Ragas (4 metriques RAG) |
| Deploiement | Docker + docker-compose |

**Le systeme est fonctionnel, teste, et pret pour la demo.**

---

<!-- _class: title -->

# Merci

## Questions ?
