import re


def fake_classify(message: str) -> dict:
    m = message.lower()
    if "invoice" in m or "charge" in m or "billing" in m or "refund" in m:
        return {"category": "Billing Issue", "urgency": "medium", "confidence": 0.92}
    if "outage" in m or "is down" in m or "stopped loading" in m or "multiple users" in m:
        return {"category": "Incident/Outage", "urgency": "high", "confidence": 0.90}
    if "crash" in m or "error" in m or "403" in m:
        return {"category": "Bug Report", "urgency": "high", "confidence": 0.88}
    if "feature" in m or "would be great" in m or "add support" in m:
        return {"category": "Feature Request", "urgency": "low", "confidence": 0.85}
    if "sso" in m or "how do i" in m or "how to" in m or "?" in m:
        return {"category": "Technical Question", "urgency": "low", "confidence": 0.80}
    return {"category": "Technical Question", "urgency": "low", "confidence": 0.55}


URGENT_WORDS = [
    "urgent", "asap", "immediately", "right now", "outage",
    "down for all users", "multiple users", "all users", "data loss",
    "charged twice", "crash", "cannot", "can't", "stopped",
]


def fake_enrich(message: str) -> dict:
    amount_texts = re.findall(r"\$\d+(?:,\d{3})*(?:\.\d+)?", message)
    amounts_usd = [float(a.replace("$", "").replace(",", "")) for a in amount_texts]
    invoice_ids = re.findall(r"#\d+", message)
    error_codes = re.findall(r"(?i)(?:error|code|http)\s*:?\s*([45]\d{2})\b", message)
    error_codes += re.findall(r"(?i)\b([45]\d{2})\s+(?:error|code)", message)
    urls = re.findall(r"https?://\S+", message)
    first_sentence = re.split(r"(?<=[.!?])\s", message.strip())[0]
    low = message.lower()
    signal = next((w for w in URGENT_WORDS if w in low), "none")
    return {
        "entities": amount_texts + invoice_ids,
        "identifiers": invoice_ids + error_codes + urls,
        "amounts_usd": amounts_usd,
        "core_issue": first_sentence[:160],
        "urgency_signal": signal,
    }


def fake_summarize(state: dict) -> str:
    return (
        f"{state.get('category', 'unknown')} request "
        f"({state.get('urgency', 'unknown')} urgency), "
        f"queue: {state.get('queue', 'not set')}."
    )
