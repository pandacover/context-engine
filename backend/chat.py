from __future__ import annotations

import os
from typing import Annotated, Any, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from retrieval_pipeline import RetrievalPipeline, RetrievalPipelineResult

load_dotenv()

DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_OLLAMA_CHAT_MODEL = "llama3.2"


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    query: str
    context: str
    retrieval: RetrievalPipelineResult | None


class ChatOrchestrator:
    """LangGraph chat orchestration over retrieved context.

    Graph shape:
        START -> tool_call -> llm_call -> END

    The tool call retrieves context for the latest user message. The LLM call
    uses that context plus the message history to answer the user.
    """

    def __init__(
        self,
        retrieval_pipeline: RetrievalPipeline,
        model: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
    ):
        self.retrieval_pipeline = retrieval_pipeline
        self.llm = ChatOllama(
            model=model or os.getenv("OLLAMA_CHAT_MODEL", DEFAULT_OLLAMA_CHAT_MODEL),
            base_url=base_url or os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_BASE_URL),
            client_kwargs=self._client_kwargs(api_key),
        )
        self.graph = self._build_graph()

    def invoke(self, messages: list[BaseMessage | dict[str, Any]]) -> ChatState:
        normalized_messages = [self._normalize_message(message) for message in messages]
        initial_state: ChatState = {
            "messages": normalized_messages,
            "query": "",
            "context": "",
            "retrieval": None,
        }
        return self.graph.invoke(initial_state)

    def _build_graph(self):
        graph = StateGraph(ChatState)
        graph.add_node("tool_call", self._tool_call)
        graph.add_node("llm_call", self._llm_call)
        graph.add_edge(START, "tool_call")
        graph.add_edge("tool_call", "llm_call")
        graph.add_edge("llm_call", END)
        return graph.compile()

    def _tool_call(self, state: ChatState) -> dict[str, Any]:
        query = self._latest_user_prompt(state["messages"])
        retrieval = self.retrieval_pipeline.run(query)
        return {
            "query": query,
            "context": retrieval.context,
            "retrieval": retrieval,
        }

    def _llm_call(self, state: ChatState) -> dict[str, list[BaseMessage]]:
        system_message = SystemMessage(
            content=(
                "You are a precise document assistant. Answer using the retrieved context. "
                "If the context is insufficient, say what is missing. Cite chunk keys or source metadata when available.\n\n"
                f"Retrieved context:\n{state['context']}"
            )
        )
        response = self.llm.invoke([system_message, *state["messages"]])
        return {"messages": [response]}

    def _latest_user_prompt(self, messages: list[BaseMessage]) -> str:
        for message in reversed(messages):
            if isinstance(message, HumanMessage):
                return str(message.content)
        raise ValueError("Message history must include at least one user message.")

    def _normalize_message(self, message: BaseMessage | dict[str, Any]) -> BaseMessage:
        if isinstance(message, BaseMessage):
            return message

        role = message.get("role")
        content = str(message.get("content", ""))

        if role in {"user", "human"}:
            return HumanMessage(content=content)
        if role in {"assistant", "ai"}:
            return AIMessage(content=content)
        if role == "system":
            return SystemMessage(content=content)

        raise ValueError(f"Unsupported message role: {role}")

    def _client_kwargs(self, api_key: str | None) -> dict[str, Any] | None:
        resolved_api_key = api_key if api_key is not None else os.getenv("OLLAMA_API_KEY")
        if not resolved_api_key:
            return None
        return {"headers": {"Authorization": f"Bearer {resolved_api_key}"}}
