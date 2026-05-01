# Project 9 — Concevez et deployez un systeme RAG

## Contexte

**Role** : Data scientist freelance
**Client** : Puls-Events — plateforme d'evenements culturels
**Contact** : Jeremy, responsable technique
**Mission** : Livrer un POC (Proof of Concept) d'un chatbot intelligent capable de repondre a des questions utilisateurs sur les evenements culturels, en s'appuyant sur un systeme RAG (Retrieval-Augmented Generation)
**Donnees** : API Open Agenda (evenements publics)

---

## Email de Jeremy

> Salut,
>
> Comme convenu, on a besoin que tu finalises une **version fonctionnelle** du POC pour notre assistant intelligent.
>
> L'objectif est de demontrer aux equipes produit et marketing que notre plateforme peut integrer un chatbot capable de **repondre aux questions des utilisateurs** en s'appuyant sur les **donnees d'evenements** issues de **l'API Open Agenda**.
>
> Pour ce POC, tu peux cibler une **zone geographique de ton choix**, tant que les evenements selectionnes sont **recents (moins d'un an)**.
>
> Voici ce que nous attendons :
> - **Un systeme RAG fonctionnel** integrant LangChain, Mistral et Faiss, avec des scripts permettant la reconstruction de l'index vectoriel
> - **Une API REST** (FastAPI ou Flask) exposant le systeme : envoyer une question → recevoir une reponse augmentee
> - **Un rapport technique** (PDF ou README) documentant l'architecture, les choix technologiques, les modeles utilises, les resultats
> - **Un jeu de test annote** (questions/reponses de reference) pour mesurer la qualite des reponses generees
> - **Des tests unitaires** pour valider l'indexation des donnees et les performances du systeme, et l'automatisation des metriques d'evaluation
>
> Tu peux organiser ton depot GitHub de maniere claire, avec des dossiers pour les scripts, les tests, et la documentation.
>
> Nous attendons une **demo live** en reunion avec un exemple d'utilisation de l'API. Tu pourras conteneuriser avec Docker.
>
> Appuie-toi sur une **presentation PowerPoint** (10 a 15 slides) pour exposer les objectifs, le fonctionnement du systeme, les resultats.
>
> PJ : [Template de rapport technique](https://s3.eu-west-1.amazonaws.com/course.oc-static.com/projects/1047_Data+Scientist+ML/P9_DSML_1047/Template+de+rapport+technique.docx)

---

## Etapes guidees

### Etape 1 — Configurer l'environnement

**Resultats attendus** :
- Environnement de developpement (virtualenv ou conda)
- Fichier `requirements.txt` ou `environment.yml`
- Fichier `README.md` : objectifs, structure du projet, instructions de reproduction

**Points de vigilance** :
- Verifier compatibilite des bibliotheques (Faiss et LangChain notamment)
- Privilegier `faiss-cpu` a `faiss-gpu` pour la portabilite
- Ne jamais versionner la cle API Mistral → utiliser un fichier `.env`
- Tester l'environnement sur une nouvelle machine apres suppression du cache

**Imports a valider** :
```python
import faiss
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from mistral import MistralClient
```

### Etape 2 — Pre-processing des donnees Open Agenda

**Resultats attendus** :
- Jeu de donnees d'evenements propre et structure, pret a etre indexe
- Filtrage par localisation et periode (evenements de moins d'un an)

**Outils** :
- API Open Agenda (OpenDataSoft)
- Pandas pour la manipulation
- Mistral pour la generation de vecteurs

**Points de vigilance** :
- Attention aux donnees manquantes ou incorrectes
- Verifier la pertinence des filtres

**Ressource** : [OpenAgenda API Documentation](https://data.opendatasoft.com/api/explore/v2.1/console)

### Etape 3 — Base de donnees vectorielle avec Faiss

**Resultats attendus** :
- Base Faiss contenant les evenements indexes par vecteurs semantiques
- Decoupage des textes en chunks avant vectorisation
- Vectorisation de chaque chunk et indexation dans FAISS

**Outils** :
- Faiss pour l'indexation vectorielle
- LangChain pour interagir avec Faiss

**Points de vigilance** :
- Index optimise pour des recherches rapides (bons algorithmes Faiss)
- Verifier que tous les evenements ont ete indexes
- Stocker les metadonnees des evenements (pas seulement les vecteurs)

**Ressource** : [Faiss Index Guide](https://github.com/facebookresearch/faiss/wiki/Indexing-1M-vectors)

### Etape 4 — Integrer LangChain pour le systeme RAG

**Resultats attendus** :
- Chatbot capable de fournir des recommandations d'evenements et d'interagir avec l'utilisateur
- Une reponse IA est correcte si elle a le meme sens et contient les memes informations que la reponse de reference

**Outils** :
- LangChain pour la gestion des interactions (orchestration Faiss ↔ Mistral)
- Mistral pour la generation de reponses (via [plateforme Mistral](https://docs.mistral.ai/deployment/laplateforme/overview/))

**Points de vigilance** :
- Reponses pertinentes et bien formulees
- Tester plusieurs scenarios d'interaction
- L'historique de conversation n'est PAS necessaire dans le POC

### Etape 5 — API REST pour exposer le systeme RAG

**Resultats attendus** :
- API REST locale exposant le systeme RAG
- Endpoint `/ask` (POST) : envoyer une question → recevoir une reponse generee
- Endpoint `/rebuild` (GET ou POST) : reconstruire la base vectorielle a la demande
- Documentation Swagger generee automatiquement (si FastAPI)
- Test fonctionnel de l'API dans un script `api_test.py`

**Outils** :
- FastAPI ou Flask
- Uvicorn (si FastAPI)
- LangChain
- Python requests ou httpx pour les tests d'API
- **Ragas** pour evaluer automatiquement la qualite des reponses generees (pipeline de test automatise `evaluate_rag.py`)

**Points de vigilance** :
- Gerer correctement les erreurs (questions vides, mauvaise requete)
- Ne pas exposer d'informations sensibles (cle API)
- Eviter de relancer toute la chaine a chaque appel
- Proteger les endpoints sensibles (`/rebuild`)
- Separer logique metier (RAG) du code d'API

### Etape 6 — Conteneurisation, deploiement local et demo

**Resultats attendus** :
- Script de build de l'index vectoriel + Dockerfile pour builder et run l'API
- Demo live fluide : question posee → reponse retournee
- Presentation PowerPoint (10 a 15 slides) incluant :
  - Objectif et contexte du projet
  - Architecture technique (conteneurisation + API)
  - Donnees utilisees et modeles choisis
  - Resultats et evaluation du systeme
  - Perspectives d'amelioration
- Capacite a repondre a des questions techniques et metier lors de la soutenance

**Outils** :
- Docker, Docker Compose (facultatif)
- FastAPI (recommande pour Swagger UI) ou Flask
- Terminal, Postman ou navigateur pour tester les endpoints
- GitHub pour versionner

**Points de vigilance** :
- Ne pas dependre d'une connexion Internet instable pour la demo (version locale)
- Verifier compatibilite de toutes les dependances
- Preparer 2-3 scenarios d'usage realistes (ex: "Quels evenements jazz a Paris cette semaine ?")
- Preparer une courte explication metier de ce qu'est un systeme RAG

---

## Livrables

| # | Livrable | Format |
|---|----------|--------|
| 1 | **Systeme RAG fonctionnel** (LangChain + Mistral + Faiss) | Code Python (repo GitHub) |
| 2 | **API REST** (FastAPI ou Flask) exposant le systeme | Code Python |
| 3 | **Rapport technique** : architecture, choix technos, modeles, resultats | PDF ou README |
| 4 | **Jeu de test annote** (Q/A de reference) + **tests unitaires** | Fichiers Python/JSON |
| 5 | **Presentation PowerPoint** (10-15 slides) | PPT/PDF |
| 6 | **Demo live** de l'API | Soutenance |

**Nommage** : `Nom_Prenom_1_liengithub_mmaaaa`

---

## Soutenance (30 minutes)

L'evaluateur joue le role de **Jeremy** (responsable technique Puls-Events).

### Presentation des livrables (15 min)
- Presentation orale du systeme RAG developpe
- Demonstration de l'API : interrogation en direct et retour de reponses
- Presentation du rapport technique et des resultats
- Parcours de la structure du depot GitHub et des principaux scripts

### Discussion (10 min)
L'evaluateur challengera sur :
- Choix de modele et d'architecture
- Gestion des donnees et qualite des embeddings
- Evaluation de la performance du systeme
- Limites de la solution actuelle
- Reproductibilite, industrialisation et usage metier de l'API

### Debrief (5 min)
- Retour de l'evaluateur, discussion libre

---

## Stack technique imposee

| Composant | Technologie |
|-----------|-------------|
| Orchestration RAG | **LangChain** |
| LLM | **Mistral** (via API) |
| Base vectorielle | **Faiss** (faiss-cpu) |
| Embeddings | HuggingFaceEmbeddings ou Mistral |
| API | **FastAPI** (recommande) ou Flask |
| Conteneurisation | **Docker** |
| Evaluation | **Ragas** |
| Donnees | **API Open Agenda** (OpenDataSoft) |

---

## Ressources pedagogiques

### Fondamentaux
- [Pipeline de donnees RAG - Azure Databricks](https://learn.microsoft.com/fr-fr/azure/databricks/generative-ai/tutorials/ai-cookbook/fundamentals-data-pipeline-steps)
- [Representations vectorielles (embeddings) - Google ML](https://developers.google.com/machine-learning/crash-course/embeddings/embedding-space?hl=fr)

### Documentations
- [Faiss](https://faiss.ai/)
- [Mistral AI](https://docs.mistral.ai/)
- [LangChain](https://python.langchain.com/docs)

### Tutoriels
- [Build a RAG with LangChain](https://python.langchain.com/docs/tutorials/rag/)
- [LangChain + Faiss integration](https://python.langchain.com/docs/integrations/vectorstores/faiss)
- [FastAPI MCP Server Guide](https://huggingface.co/blog/lynn-mikami/fastapi-mcp-server)

---

## Fiche d'auto-evaluation
[Telecharger la fiche](https://s3.eu-west-1.amazonaws.com/course.oc-static.com/projects/1047_Data+Scientist+ML/P9_DSML_1047/Fiche+d'auto-e%CC%81valuation+editable+-+Concevez+et+de%CC%81ployez+un+syste%CC%80me+RAG.pdf)
