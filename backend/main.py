from __future__ import annotations

from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from chat import ChatOrchestrator
from ingestion_pipeline import IngestionPipeline
from retrieval_pipeline import RetrievalPipeline

app = FastAPI(title="Context Engine API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ingestion_pipeline = IngestionPipeline()
retrieval_pipeline = RetrievalPipeline(ingestion_pipeline.ingester)
chat_orchestrator = ChatOrchestrator(retrieval_pipeline)
uploaded_documents: list[DocumentResponse] = []


class ChunkResponse(BaseModel):
    text: str
    metadata: dict[str, Any]


class DocumentResponse(BaseModel):
    filename: str
    content_type: str | None
    extension: str
    text: str
    metadata: dict[str, Any]
    chunks: list[ChunkResponse]


class IngestResponse(BaseModel):
    count: int
    total_chunks: int
    dense_ids: list[str]
    documents: list[DocumentResponse]


class DocumentsResponse(BaseModel):
    count: int
    documents: list[DocumentResponse]


class RetrieveRequest(BaseModel):
    query: str


class RetrievedDocumentResponse(BaseModel):
    text: str
    metadata: dict[str, Any]


class RetrieveResponse(BaseModel):
    query: str
    context: str
    dense: list[RetrievedDocumentResponse]
    sparse: list[RetrievedDocumentResponse]
    fused: list[RetrievedDocumentResponse]


class ChatMessageRequest(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessageRequest]


class ChatMessageResponse(BaseModel):
    role: str
    content: str


class ChatResponse(BaseModel):
    query: str
    context: str
    messages: list[ChatMessageResponse]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/documents", response_model=DocumentsResponse)
def get_documents() -> DocumentsResponse:
    return DocumentsResponse(count=len(uploaded_documents), documents=uploaded_documents)


@app.post("/documents", response_model=IngestResponse)
async def ingest_documents(files: list[UploadFile] = File(...)) -> IngestResponse:
    """Accept txt, pdf, markdown, and json documents as multipart uploads."""
    if not files:
        raise HTTPException(status_code=400, detail="Upload at least one document.")

    try:
        pipeline_result = await ingestion_pipeline.run(files)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to ingest documents: {exc}") from exc

    documents = [
        DocumentResponse(
            filename=str(processed.document.metadata.get("source", "untitled")),
            content_type=processed.document.metadata.get("content_type"),
            extension=str(processed.document.metadata.get("extension", "")),
            text=processed.document.page_content,
            metadata=processed.document.metadata,
            chunks=[
                ChunkResponse(text=chunk.page_content, metadata=chunk.metadata)
                for chunk in processed.chunks
            ],
        )
        for processed in pipeline_result.processed_documents
    ]

    uploaded_documents.extend(documents)

    return IngestResponse(
        count=len(documents),
        total_chunks=pipeline_result.ingestion_result.document_count,
        dense_ids=pipeline_result.ingestion_result.dense_ids,
        documents=documents,
    )


@app.post("/retrieve", response_model=RetrieveResponse)
def retrieve_documents(request: RetrieveRequest) -> RetrieveResponse:
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    try:
        result = retrieval_pipeline.run(request.query)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve documents: {exc}") from exc

    return RetrieveResponse(
        query=request.query,
        context=result.context,
        dense=[_document_response(document) for document in result.retrieval_result.dense],
        sparse=[_document_response(document) for document in result.retrieval_result.sparse],
        fused=[_document_response(document) for document in result.retrieval_result.fused],
    )


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    if not request.messages:
        raise HTTPException(status_code=400, detail="Message history cannot be empty.")

    try:
        state = chat_orchestrator.invoke([message.model_dump() for message in request.messages])
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to run chat: {exc}") from exc

    return ChatResponse(
        query=state["query"],
        context=state["context"],
        messages=[_chat_message_response(message) for message in state["messages"]],
    )


def _document_response(document: Any) -> RetrievedDocumentResponse:
    return RetrievedDocumentResponse(
        text=document.page_content,
        metadata=document.metadata,
    )


def _chat_message_response(message: Any) -> ChatMessageResponse:
    if getattr(message, "type", None) == "human":
        role = "user"
    elif getattr(message, "type", None) == "ai":
        role = "assistant"
    elif getattr(message, "type", None) == "system":
        role = "system"
    else:
        role = str(getattr(message, "type", "unknown"))

    return ChatMessageResponse(role=role, content=str(message.content))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
