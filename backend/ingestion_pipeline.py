from __future__ import annotations

from dataclasses import dataclass

from fastapi import UploadFile
from langchain_core.documents import Document

from document_chunker import DocumentChunker
from document_loader import UploadDocumentLoader
from ingestion import DocumentIngestion, IngestionResult
from timing import timed


@dataclass
class ProcessedDocument:
    document: Document
    chunks: list[Document]


@dataclass
class IngestionPipelineResult:
    processed_documents: list[ProcessedDocument]
    ingestion_result: IngestionResult

    @property
    def chunks(self) -> list[Document]:
        return [
            chunk
            for processed_document in self.processed_documents
            for chunk in processed_document.chunks
        ]


class IngestionPipeline:
    """Load uploaded documents, chunk them, and ingest the chunks."""

    def __init__(
        self,
        loader: UploadDocumentLoader | None = None,
        chunker: DocumentChunker | None = None,
        ingester: DocumentIngestion | None = None,
    ):
        self.loader = loader or UploadDocumentLoader()
        self.chunker = chunker or DocumentChunker()
        self.ingester = ingester or DocumentIngestion()

    async def run(self, uploads: list[UploadFile]) -> IngestionPipelineResult:
        with timed("load documents"):
            documents = await self.loader.load_many(uploads)

        with timed("chunk documents"):
            processed_documents = [
                ProcessedDocument(
                    document=document,
                    chunks=self.chunker.chunk(document),
                )
                for document in documents
            ]

        chunks = [
            chunk
            for processed_document in processed_documents
            for chunk in processed_document.chunks
        ]
        print(f"[ingestion] documents={len(documents)} chunks={len(chunks)}")

        with timed("ingest chunks"):
            ingestion_result = self.ingester.ingest(chunks)

        return IngestionPipelineResult(
            processed_documents=processed_documents,
            ingestion_result=ingestion_result,
        )
