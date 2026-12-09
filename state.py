from typing import TypedDict, Optional, List


class TriageState(TypedDict, total=False):
    # input
    message: str
    # classify node
    category: str
    urgency: str
    confidence: float
    # enrich node
    entities: List[str]
    core_issue: str
    identifiers: List[str]
    amounts_usd: List[float]
    urgency_signal: str
    # routing
    queue: str
    # escalation check
    escalate: bool
    escalation_reason: Optional[str]
    # summarize node
    summary: str
    # input extras
    message_id: str
    source: str
    # write node
    record: dict