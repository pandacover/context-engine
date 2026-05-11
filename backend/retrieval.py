from __future__ import annotations

from dataclasses import dataclass

import bm25s
from langchain_core.documents import Document

from ingestion import DocumentIngestion


@dataclass
class RetrievalResult:
    dense: list[Document]
    sparse: list[Document]
    fused: list[Document]


class DocumentRetriever:
    """Run dense, sparse, and reciprocal-rank-fused retrieval."""

    def __init__(
        self,
        ingester: DocumentIngestion,
        k: int = 10,
        rrf_k: int = 60,
        dense_weight: float = 0.5,
        sparse_weight: float = 0.5,
        fusion_limit: int = 4,
    ):
        self.ingester = ingester
        self.k = k
        self.rrf_k = rrf_k
        self.dense_weight = dense_weight
        self.sparse_weight = sparse_weight
        self.fusion_limit = fusion_limit

    def retrieve(self, query: str) -> RetrievalResult:
        dense = self.dense_search(query)
        sparse = self.sparse_search(query)
        fused = reciprocal_rank_fusion(
            [(dense, self.dense_weight), (sparse, self.sparse_weight)],
            k=self.rrf_k,
            limit=self.fusion_limit,
        )

        return RetrievalResult(dense=dense, sparse=sparse, fused=fused)

    def dense_search(self, query: str) -> list[Document]:
        # InMemoryVectorStore embeds the query with the configured Ollama embedder
        # before running similarity search.
        return self.ingester.dense_index.similarity_search(query, k=self.k)

    def sparse_search(self, query: str) -> list[Document]:
        if self.ingester.sparse_index is None:
            return []

        query_tokens = bm25s.tokenize([query], show_progress=False)
        k = min(self.k, len(self.ingester.sparse_documents))
        results, _scores = self.ingester.sparse_index.retrieve(
            query_tokens,
            corpus=self.ingester.sparse_documents,
            k=k,
            show_progress=False,
        )

        return list(results[0]) if len(results) else []


def reciprocal_rank_fusion(
    ranked_results: list[tuple[list[Document], float]],
    k: int = 60,
    limit: int = 10,
) -> list[Document]:
    scores: dict[str, float] = {}
    documents_by_key: dict[str, Document] = {}

    for results, weight in ranked_results:
        for rank, document in enumerate(results, start=1):
            key = _document_key(document)
            documents_by_key[key] = document
            scores[key] = scores.get(key, 0.0) + (weight * (1.0 / (k + rank)))

    ranked_keys = sorted(scores, key=scores.get, reverse=True)
    return [documents_by_key[key] for key in ranked_keys[:limit]]


def _document_key(document: Document) -> str:
    chunk_key = document.metadata.get("chunk_key")
    if isinstance(chunk_key, str) and chunk_key:
        return chunk_key

    return f"{document.metadata.get('source', 'document')}:{hash(document.page_content)}"
