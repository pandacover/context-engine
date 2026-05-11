from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from typing import Any

from fastapi import HTTPException, UploadFile
from langchain_core.documents import Document
from pypdf import PdfReader


class UploadDocumentLoader:
    """Load uploaded txt, pdf, markdown, and json files into LangChain Documents."""

    SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".md", ".markdown", ".json"}

    async def load(self, upload: UploadFile) -> Document:
        filename = upload.filename or "untitled"
        extension = Path(filename).suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail=(
                    f"Unsupported file type for '{filename}'. "
                    "Supported: txt, pdf, md, markdown, json."
                ),
            )

        data = await upload.read()
        text, metadata = self.extract_text(data, extension)
        metadata.update(
            {
                "source": filename,
                "content_type": upload.content_type,
                "extension": extension,
            }
        )

        return Document(page_content=text, metadata=metadata)

    async def load_many(self, uploads: list[UploadFile]) -> list[Document]:
        if not uploads:
            raise HTTPException(status_code=400, detail="Upload at least one document.")

        return [await self.load(upload) for upload in uploads]

    def extract_text(self, data: bytes, extension: str) -> tuple[str, dict[str, Any]]:
        if extension == ".pdf":
            return self.extract_pdf_text(data)

        raw_text = data.decode("utf-8", errors="replace")

        if extension == ".json":
            try:
                parsed = json.loads(raw_text)
            except json.JSONDecodeError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid JSON document: {exc.msg}") from exc

            return json.dumps(parsed, indent=2, ensure_ascii=False), {
                "format": "json",
                "json_type": type(parsed).__name__,
            }

        return raw_text, {"format": extension.lstrip(".")}

    def extract_pdf_text(self, data: bytes) -> tuple[str, dict[str, Any]]:
        try:
            reader = PdfReader(BytesIO(data))
            page_texts = [(page.extract_text() or "") for page in reader.pages]
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Could not read PDF document.") from exc

        return "\n\n".join(page_texts).strip(), {
            "format": "pdf",
            "pages": len(page_texts),
            "pages_content": page_texts,
        }
