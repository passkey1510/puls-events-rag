import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import INDEX_DIR, EMBEDDING_MODEL, MISTRAL_MODEL
from app.schemas import AskRequest, AskResponse, RebuildResponse, HealthResponse
from app.rag.chain import build_rag_chain, ask
from app.rag.vectorstore import load_index, build_index

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if INDEX_DIR.exists() and (INDEX_DIR / "index.faiss").exists():
        logger.info("Loading FAISS index ...")
        vectorstore = load_index()
        chain, retriever = build_rag_chain(vectorstore)
        app.state.vectorstore = vectorstore
        app.state.chain = chain
        app.state.retriever = retriever
        logger.info(
            f"Index loaded: {vectorstore.index.ntotal} documents"
        )
    else:
        logger.warning("No FAISS index found. Use /rebuild to create one.")
        app.state.vectorstore = None
        app.state.chain = None
        app.state.retriever = None
    yield


app = FastAPI(
    title="Puls-Events RAG API",
    description="Chatbot intelligent pour evenements culturels — POC",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health():
    vs = app.state.vectorstore
    return HealthResponse(
        status="ok",
        index_loaded=vs is not None,
        num_documents=vs.index.ntotal if vs else 0,
        embedding_model=EMBEDDING_MODEL,
        llm_model=MISTRAL_MODEL,
    )


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):
    if app.state.chain is None:
        raise HTTPException(
            status_code=503,
            detail="Index not loaded. Call /rebuild first.",
        )

    result = ask(app.state.chain, app.state.retriever, request.question)
    return AskResponse(
        question=result["question"],
        answer=result["answer"],
        sources=result["sources"],
        num_contexts_retrieved=len(result["contexts"]),
    )


@app.post("/rebuild", response_model=RebuildResponse)
def rebuild():
    from scripts.fetch_events import fetch_and_save_events

    num_events = fetch_and_save_events()
    vectorstore = build_index()
    chain, retriever = build_rag_chain(vectorstore)

    app.state.vectorstore = vectorstore
    app.state.chain = chain
    app.state.retriever = retriever

    return RebuildResponse(
        status="rebuilt",
        num_events_fetched=num_events,
        num_documents_indexed=vectorstore.index.ntotal,
    )
