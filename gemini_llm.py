from typing import Literal

from pydantic import BaseModel, Field

from llm import get_llm

CLASSIFY_PROMPT = (
    "You triage support requests for ArcVault. Classify the message into "
    "exactly one category: Bug Report, Feature Request, Billing Issue, "
    "Technical Question, Incident/Outage. Choose urgency low, medium or high. "
    "Give a confidence between 0 and 1 (low if the message is vague)."
)

ENRICH_PROMPT = (
    "Extract identifiers from the support message as a list of short strings: "
    "invoice numbers like #8821, dollar amounts written with a leading $ like "
    "$1,240, account URLs, and error codes like 403. Return an empty list if "
    "there are none. Do not invent anything."
)

SUMMARY_PROMPT = (
    "Write a 2 sentence summary of this support request for the team that "
    "receives it. Say what the customer needs and why it matters."
)


class Classification(BaseModel):
    category: Literal[
        "Bug Report",
        "Feature Request",
        "Billing Issue",
        "Technical Question",
        "Incident/Outage",
    ]
    urgency: Literal["low", "medium", "high"]
    confidence: float = Field(ge=0, le=1)


class Enrichment(BaseModel):
    entities: list[str]


def real_classify(message: str) -> dict:
    llm = get_llm().with_structured_output(Classification)
    out = llm.invoke([("system", CLASSIFY_PROMPT), ("human", message)])
    return {
        "category": out.category,
        "urgency": out.urgency,
        "confidence": out.confidence,
    }


def real_enrich(message: str) -> dict:
    llm = get_llm().with_structured_output(Enrichment)
    out = llm.invoke([("system", ENRICH_PROMPT), ("human", message)])
    return {"entities": out.entities}


def real_summarize(state: dict) -> str:
    llm = get_llm()
    text = (
        f"Category: {state.get('category')}\n"
        f"Urgency: {state.get('urgency')}\n"
        f"Queue: {state.get('queue')}\n"
        f"Message: {state.get('message')}"
    )
    out = llm.invoke([("system", SUMMARY_PROMPT), ("human", text)])
    return out.content if isinstance(out.content, str) else str(out.content)