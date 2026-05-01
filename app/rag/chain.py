from datetime import date

from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_mistralai import ChatMistralAI

from app.config import MISTRAL_API_KEY, MISTRAL_MODEL, RETRIEVER_K
from app.rag.prompts import RAG_PROMPT_TEMPLATE


def _format_docs(docs: list) -> str:
    return "\n\n---\n\n".join(doc.page_content for doc in docs)


def _today() -> str:
    return date.today().strftime("%A %d %B %Y")


def build_rag_chain(vectorstore: FAISS):
    retriever = vectorstore.as_retriever(search_kwargs={"k": RETRIEVER_K})
    prompt = ChatPromptTemplate.from_template(RAG_PROMPT_TEMPLATE)
    llm = ChatMistralAI(
        model=MISTRAL_MODEL,
        api_key=MISTRAL_API_KEY,
        temperature=0.1,
    )

    chain = (
        {
            "context": retriever | _format_docs,
            "question": RunnablePassthrough(),
            "today": lambda _: _today(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain, retriever


def ask(chain, retriever, question: str) -> dict:
    docs = retriever.invoke(question)
    answer = chain.invoke(question)
    sources = [
        {"title": d.metadata.get("title", ""), "url": d.metadata.get("url", "")}
        for d in docs
    ]
    contexts = [d.page_content for d in docs]
    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "contexts": contexts,
    }
