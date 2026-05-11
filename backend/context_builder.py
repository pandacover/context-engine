from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Iterable

from langchain_core.documents import Document

from retrieval import RetrievalResult


SOURCE_METADATA_KEYS = ("source", "content_type", "extension", "format")
CHUNK_METADATA_EXCLUDE_KEYS = (*SOURCE_METADATA_KEYS, "pages_content")


@dataclass
class ContextSection:
    title: str
    metadata: dict[str, Any]
    content: str


class ContextBuilder:
    """Build model-ready context from retriever results.

    Chunks are grouped only by source. Each source section includes source
    metadata, and each chunk includes its own page/header/section metadata.
    """

    def build_from_retrieval_result(
        self,
        result: RetrievalResult,
        use_fused: bool = True,
    ) -> str:
        documents = result.fused if use_fused else [*result.dense, *result.sparse]
        return self.build(documents)

    def build(self, documents: Iterable[Document]) -> str:
        sections: list[str] = []

        for source, source_documents in self._group_by_source(documents).items():
            source_metadata = self._source_metadata(source_documents)
            sections.append(f"## Source: {source}")
            sections.append(self._format_metadata(source_metadata))

            for document in sorted(
                source_documents,
                key=lambda doc: doc.metadata.get("chunk_index", 0),
            ):
                chunk_key = document.metadata.get("chunk_key", "unknown")
                chunk_metadata = self._chunk_metadata(document.metadata)
                sections.append(
                    f"### Chunk: {chunk_key}\n"
                    f"{self._format_metadata(chunk_metadata)}\n\n"
                    f"{document.page_content}"
                )

        return "\n\n".join(section for section in sections if section)

    def build_sections(self, documents: Iterable[Document]) -> list[ContextSection]:
        context_sections: list[ContextSection] = []

        for source, source_documents in self._group_by_source(documents).items():
            source_metadata = self._source_metadata(source_documents)
            content = "\n\n".join(
                self._format_chunk(document)
                for document in sorted(
                    source_documents,
                    key=lambda doc: doc.metadata.get("chunk_index", 0),
                )
            )
            context_sections.append(
                ContextSection(
                    title=f"Source: {source}",
                    metadata=source_metadata,
                    content=content,
                )
            )

        return context_sections

    def _format_chunk(self, document: Document) -> str:
        chunk_key = document.metadata.get("chunk_key", "unknown")
        chunk_metadata = self._chunk_metadata(document.metadata)
        return (
            f"### Chunk: {chunk_key}\n"
            f"{self._format_metadata(chunk_metadata)}\n\n"
            f"{document.page_content}"
        )

    def _group_by_source(self, documents: Iterable[Document]) -> dict[str, list[Document]]:
        groups: dict[str, list[Document]] = defaultdict(list)
        for document in documents:
            source = str(document.metadata.get("source") or "Unknown source")
            groups[source].append(document)
        return dict(groups)

    def _source_metadata(self, documents: list[Document]) -> dict[str, Any]:
        if not documents:
            return {}

        first_metadata = documents[0].metadata
        return {
            key: first_metadata[key]
            for key in SOURCE_METADATA_KEYS
            if key in first_metadata
        }

    def _chunk_metadata(self, metadata: dict[str, Any]) -> dict[str, Any]:
        return {
            key: value
            for key, value in metadata.items()
            if key not in CHUNK_METADATA_EXCLUDE_KEYS
        }

    def _format_metadata(self, metadata: dict[str, Any]) -> str:
        if not metadata:
            return ""
        pairs = ", ".join(f"{key}={value}" for key, value in metadata.items())
        return f"Metadata: {pairs}"
