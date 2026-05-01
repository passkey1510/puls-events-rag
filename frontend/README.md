# Puls-Events — Frontend Chatbot

Interface React qui interagit avec l'API RAG (FastAPI) pour le chatbot Puls-Events.

## Stack

- React 18 + Vite
- CSS pur (pas de framework UI)

## Installation

```bash
cd frontend
npm install
```

## Lancement

Demarrer le backend en premier :

```bash
# Dans project-9/
uvicorn app.main:app --port 8000
```

Puis le frontend :

```bash
cd frontend
npm run dev
```

L'app est accessible sur http://localhost:5173

## Configuration

Par defaut, le frontend appelle `http://localhost:8000`. Pour pointer vers une autre URL :

```bash
echo "VITE_API_URL=http://your-api-url:8000" > .env
```

## Build production

```bash
npm run build
```

Les fichiers statiques sont generes dans `dist/`.

## Fonctionnalites

- Interface de chat avec messages user/assistant
- Indicateur de statut de l'API (en ligne / hors ligne, nb d'evenements indexes)
- Affichage des sources (titres + liens) sous chaque reponse
- Questions suggerees au demarrage
- Animation de chargement pendant la requete
- Gestion des erreurs API
