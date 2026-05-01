from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(
        ..., min_length=3, description="Question sur les evenements culturels"
    )


class Source(BaseModel):
    title: str | None = None
    url: str | None = None


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[Source]
    num_contexts_retrieved: int


class RebuildResponse(BaseModel):
    status: str
    num_events_fetched: int
    num_documents_indexed: int


class HealthResponse(BaseModel):
    status: str
    index_loaded: bool
    num_documents: int
    embedding_model: str
    llm_model: str
