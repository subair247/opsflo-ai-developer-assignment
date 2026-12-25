import os
from typing import Any
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

SYSTEM_PROMPT = """You are an industrial maintenance assistant.

Answer the question using ONLY the provided context.
Do not use outside knowledge or make assumptions.
If the answer is not available in the context, clearly state:
"Sufficient information is not available in the provided maintenance documents."
"""

USER_PROMPT_TEMPLATE = """Context:
{context}

Question:
{question}"""

def _get_llm() -> ChatGroq:
    """Initialize the ChatGroq client using LLM_API_KEY from .env."""
    api_key = os.getenv("LLM_API_KEY")
    if not api_key or api_key == "your_groq_api_key_here":
        raise ValueError(
            "LLM_API_KEY is missing or not set. Please update your .env file."
        )

    return ChatGroq(
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        api_key=api_key,
        temperature=0,
    )

def format_context(retrieved_chunks: list[dict[str, Any]]) -> str:
    """Combine retrieved chunks into a readable context block with source labels."""
    sections: list[str] = []
    for index, chunk in enumerate(retrieved_chunks, start=1):
        source = chunk.get("source_document", "unknown")
        content = chunk.get("content", "")
        sections.append(f"[Chunk {index} - {source}]\n{content}")
    return "\n\n".join(sections)

def generate_answer(question: str, retrieved_chunks: list[dict[str, Any]]) -> str:
    """Generate a grounded natural-language answer strictly from retrieved chunks."""
    if not retrieved_chunks:
        return "Sufficient information is not available in the provided maintenance documents."

    llm = _get_llm()
    context = format_context(retrieved_chunks)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=USER_PROMPT_TEMPLATE.format(context=context, question=question.strip())
        ),
    ]

    response = llm.invoke(messages)
    return response.content.strip()