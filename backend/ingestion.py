from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import bm25s
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from timing import timed


@dataclass
class IngestionResult:
    document_count: int
    dense_ids: list[str]


class DocumentIngestion:
    """Ingest chunked documents into dense and sparse in-memory indexes.

    Dense index:
        LangChain InMemoryVectorStore with Ollama `nomic-embed-text:v1.5` embeddings.

    Sparse index:
        bm25s BM25 over metadata tokens. The BM25 corpus stores the original
        LangChain Document objects, while the indexed tokens are generated from
        each document's metadata.
    """

    def __init__(self, embedding_model: str = "nomic-embed-text:v1.5"):
        self.embeddings = OllamaEmbeddings(model=embedding_model)
        self.dense_index = InMemoryVectorStore(self.embeddings)
        self.sparse_index: bm25s.BM25 | None = None
        self.sparse_documents: list[Document] = []

    def ingest(self, documents: list[Document]) -> IngestionResult:
        if not documents:
            return IngestionResult(document_count=0, dense_ids=[])

        with timed("dense ingest / Ollama embeddings"):
            dense_ids = self._ingest_dense(documents)
        with timed("sparse ingest / BM25"):
            self._ingest_sparse(documents)

        return IngestionResult(document_count=len(documents), dense_ids=dense_ids)

    def _ingest_dense(self, documents: list[Document]) -> list[str]:
        ids = [self._document_id(document, index) for index, document in enumerate(documents)]
        return self.dense_index.add_documents(documents, ids=ids)

    def _ingest_sparse(self, documents: list[Document]) -> None:
        self.sparse_documents = documents
        metadata_texts = [self._metadata_to_text(document.metadata) for document in documents]
        metadata_tokens = bm25s.tokenize(metadata_texts, show_progress=False)

        self.sparse_index = bm25s.BM25(corpus=documents)
        self.sparse_index.index(metadata_tokens, show_progress=False)

    def _document_id(self, document: Document, fallback_index: int) -> str:
        chunk_key = document.metadata.get("chunk_key")
        if isinstance(chunk_key, str) and chunk_key:
            return chunk_key
        return f"document-{fallback_index}"

    def _metadata_to_text(self, metadata: dict[str, Any]) -> str:
        """Flatten metadata into stable text for BM25 tokenization."""
        return json.dumps(metadata, sort_keys=True, ensure_ascii=False, default=str)
