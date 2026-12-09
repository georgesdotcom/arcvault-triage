from typing import Literal

from pydantic import BaseModel, Field

from llm import get_llm

CLASSIFY_PROMPT = (
    "You triage support requests for ArcVault. Classify the message into "
    "exactly one category:\n"
    "- Bug Report: something that worked before is broken for one customer "
    "(errors, crashes, wrong behaviour).\n"
    "- Feature Request: the customer asks for something new or an improvement.\n"
    "- Billing Issue: invoices, charges, refunds, contract rates, payments.\n"
    "- Technical Question: how to do or set up something, no sign of a defect.\n"
    "- Incident/Outage: a service is down or degraded for many users or the "
    "whole customer, or there is data loss.\n"
    "Choose urgency low, medium or high. Use high only when work is blocked or "
    "many users are affected. Give a confidence between 0 and 1 (low if the "
    "message is vague or fits two categories equally)."
)

ENRICH_PROMPT = (
    "Extract facts from the support message. Use only what is written there; "
    "never invent anything.\n"
    "- core_issue: the main problem in one short sentence.\n"
    "- identifiers: invoice numbers like #8821, error codes like 403 and "
    "account URLs, as short strings. Empty list if none.\n"
    "- amounts_usd: every dollar amount as a plain number (1240.0 for $1,240). "
    "Empty list if none.\n"
    "- urgency_signal: the exact word or phrase in the message that shows "
    "urgency (for example 'ASAP', 'down for all users'), or 'none'."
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
    core_issue: str
    identifiers: list[str]
    amounts_usd: list[float]
    urgency_signal: str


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
    amount_texts = [f"${a:,.2f}" for a in out.amounts_usd]
    return {
        "core_issue": out.core_issue,
        "identifiers": out.identifiers,
        "amounts_usd": out.amounts_usd,
        "urgency_signal": out.urgency_signal,
        "entities": amount_texts + out.identifiers,
    }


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