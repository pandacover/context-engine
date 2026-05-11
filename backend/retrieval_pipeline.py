from __future__ import annotations

from dataclasses import dataclass

from context_builder import ContextBuilder
from ingestion import DocumentIngestion
from retrieval import DocumentRetriever, RetrievalResult


@dataclass
class RetrievalPipelineResult:
    retrieval_result: RetrievalResult
    context: str


class RetrievalPipeline:
    """Retrieve documents for a query and build context from fused results."""

    def __init__(
        self,
        ingester: DocumentIngestion,
        retriever: DocumentRetriever | None = None,
        context_builder: ContextBuilder | None = None,
    ):
        self.ingester = ingester
        self.retriever = retriever or DocumentRetriever(ingester)
        self.context_builder = context_builder or ContextBuilder()

    def run(self, query: str) -> RetrievalPipelineResult:
        retrieval_result = self.retriever.retrieve(query)
        context = self.context_builder.build_from_retrieval_result(retrieval_result, use_fused=True)

        return RetrievalPipelineResult(
            retrieval_result=retrieval_result,
            context=context,
        )
