import json
from datetime import datetime, timezone
from pathlib import Path

OUT_DIR = Path("outputs")


def write_record(state):
    queue = state.get("queue", "Escalation")
    record = {
        "message_id": state.get("message_id"),
        "source": state.get("source"),
        "received_at": datetime.now(timezone.utc).isoformat(),
        "category": state.get("category"),
        "urgency": state.get("urgency"),
        "confidence": state.get("confidence"),
        "priority": (state.get("urgency") or "low").capitalize(),
        "core_issue": state.get("core_issue"),
        "identifiers": state.get("identifiers", []),
        "amounts_usd": state.get("amounts_usd", []),
        "urgency_signal": state.get("urgency_signal"),
        "routing_queue": queue,
        "escalation_flag": state.get("escalate", False),
        "escalation_reasons": state.get("escalation_reason"),
        "summary": state.get("summary"),
        "raw_message": state.get("message"),
    }
    OUT_DIR.mkdir(exist_ok=True)
    file_name = queue.lower().replace("/", "_") + ".jsonl"
    with open(OUT_DIR / file_name, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        all_path = OUT_DIR / "all_records.json"
    records = []
    if all_path.exists():
        records = json.loads(all_path.read_text(encoding="utf-8"))
    records.append(record)
    all_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return record