from queue_writer import write_record
import os

from fake_llm import fake_classify, fake_enrich, fake_summarize

USE_FAKE = os.getenv("USE_FAKE_LLM", "1") == "1"

CONFIDENCE_LIMIT = 0.70
BILLING_LIMIT = 500.0
ESCALATION_PHRASES = ["outage", "down for all users", "multiple users affected", "all users", "data loss"]

QUEUES = {
    "Bug Report": "Engineering",
    "Incident/Outage": "Engineering",
    "Feature Request": "Product",
    "Billing Issue": "Billing",
    "Technical Question": "IT/Security",
}


def classify_node(state):
    if USE_FAKE:
        return fake_classify(state["message"])
    from gemini_llm import real_classify
    return real_classify(state["message"])


def enrich_node(state):
    if USE_FAKE:
        return fake_enrich(state["message"])
    from gemini_llm import real_enrich
    return real_enrich(state["message"])


def route_node(state):
    return {"queue": QUEUES.get(state.get("category"), "Escalation")}


def _amount(text):
    try:
        return float(text.replace("$", "").replace(",", ""))
    except ValueError:
        return 0.0


def escalation_node(state):
    reasons = []
    if state.get("confidence", 1.0) < CONFIDENCE_LIMIT:
        reasons.append("low confidence")
    msg = state["message"].lower()
    for p in ESCALATION_PHRASES:
        if p in msg:
            reasons.append(f"phrase: {p}")
    if state.get("category") == "Incident/Outage":
        reasons.append("incident/outage category")
    if state.get("category") == "Billing Issue":
        amounts = [_amount(e) for e in state.get("entities", []) if e.startswith("$")]
        if amounts and max(amounts) > BILLING_LIMIT:
            reasons.append("billing amount above $500")
    if reasons:
        return {"escalate": True, "escalation_reason": ", ".join(reasons), "queue": "Escalation"}
    return {"escalate": False, "escalation_reason": None}


def summarize_node(state):
    if USE_FAKE:
        return {"summary": fake_summarize(state)}
    from gemini_llm import real_summarize
    return {"summary": real_summarize(state)}
def write_node(state):
    return {"record": write_record(state)}