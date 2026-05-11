from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from langchain_core.documents import Document
from langchain_text_splitters import (
    Language,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)


class DocumentChunker:
    """Chunk LangChain documents based on their source file format."""

    TEXT_CHUNK_SIZE = 1024
    TEXT_CHUNK_OVERLAP = 200

    MARKDOWN_HEADERS = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
        ("####", "Header 4"),
    ]

    PDF_HEADERS = [
        ("#", "Page"),
        ("##", "Section"),
        ("###", "Subsection"),
    ]

    def __init__(self, chunk_size: int = TEXT_CHUNK_SIZE, chunk_overlap: int = TEXT_CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        self.markdown_header_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=self.MARKDOWN_HEADERS,
            strip_headers=False,
        )
        self.pdf_header_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=self.PDF_HEADERS,
            strip_headers=False,
        )

    def chunk(self, document: Document) -> list[Document]:
        extension = self._extension_for(document)

        if extension == ".txt":
            chunks = self._chunk_text(document)
        elif extension in {".md", ".markdown"}:
            chunks = self._chunk_markdown(document)
        elif extension == ".pdf":
            chunks = self._chunk_pdf(document)
        elif extension == ".json":
            chunks = self._chunk_json(document)
        else:
            raise ValueError(f"Unsupported document format: {extension}")

        return self._add_chunk_keys(chunks, document)

    def _chunk_text(self, document: Document) -> list[Document]:
        return self.text_splitter.split_documents([document])

    def _chunk_markdown(self, document: Document) -> list[Document]:
        header_documents = self.markdown_header_splitter.split_text(document.page_content)
        header_documents = self._merge_metadata(header_documents, document.metadata)
        return self.text_splitter.split_documents(header_documents)

    def _chunk_pdf(self, document: Document) -> list[Document]:
        pages = document.metadata.get("pages_content")

        if not isinstance(pages, list):
            pages = [document.page_content]

        chunks: list[Document] = []
        pdf_metadata = {
            key: value
            for key, value in document.metadata.items()
            if key != "pages_content"
        }

        for index, page_text in enumerate(pages, start=1):
            page_document = Document(
                page_content=f"# Page {index}\n\n{page_text}",
                metadata={
                    **pdf_metadata,
                    "page": index,
                    "page_count": len(pages),
                },
            )
            header_documents = self.pdf_header_splitter.split_text(page_document.page_content)
            header_documents = self._merge_metadata(header_documents, page_document.metadata)
            chunks.extend(self.text_splitter.split_documents(header_documents))

        return chunks

    def _chunk_json(self, document: Document) -> list[Document]:
        try:
            separators = RecursiveCharacterTextSplitter.get_separators_for_language(Language.JSON)
        except (AttributeError, ValueError):
            # TODO: Add a JSON-specific chunking strategy if LangChain does not support JSON separators.
            return [document]

        splitter = RecursiveCharacterTextSplitter(
            separators=separators,
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )
        return splitter.split_documents([document])

    def _add_chunk_keys(self, chunks: list[Document], source_document: Document) -> list[Document]:
        source = str(source_document.metadata.get("source") or "document")

        keyed_chunks: list[Document] = []
        for index, chunk in enumerate(chunks):
            content_hash = hashlib.sha256(chunk.page_content.encode("utf-8")).hexdigest()[:12]
            chunk_key = f"{source}-{index}-{content_hash}"
            keyed_chunks.append(
                Document(
                    page_content=chunk.page_content,
                    metadata={
                        **chunk.metadata,
                        "chunk_index": index,
                        "chunk_key": chunk_key,
                    },
                )
            )

        return keyed_chunks

    def _extension_for(self, document: Document) -> str:
        extension = document.metadata.get("extension")
        if isinstance(extension, str) and extension:
            return extension.lower()

        source = document.metadata.get("source")
        if isinstance(source, str):
            return Path(source).suffix.lower()

        file_format = document.metadata.get("format")
        if isinstance(file_format, str):
            return f".{file_format.lower()}"

        return ""

    def _merge_metadata(self, documents: list[Document], metadata: dict[str, Any]) -> list[Document]:
        return [
            Document(
                page_content=doc.page_content,
                metadata={**metadata, **doc.metadata},
            )
            for doc in documents
        ]
