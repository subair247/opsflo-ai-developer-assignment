import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from models import ComplaintClassification
from prompt import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

load_dotenv()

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

def classify_complaint(complaint: str) -> ComplaintClassification:
    """Classify a maintenance complaint into a validated category and priority."""
    cleaned_complaint = complaint.strip()
    if not cleaned_complaint:
        raise ValueError("Complaint text cannot be empty.")

    llm = _get_llm()
    structured_llm = llm.with_structured_output(ComplaintClassification)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=USER_PROMPT_TEMPLATE.format(complaint=cleaned_complaint)),
    ]

    result = structured_llm.invoke(messages)

    return ComplaintClassification.model_validate(result)