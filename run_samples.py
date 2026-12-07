from graph import graph
from sample_messages import SAMPLES

for s in SAMPLES:
    result = graph.invoke(
        {
            "message_id": s["message_id"],
            "source": s["source"],
            "message": s["message"],
        }
    )
    print("ID        :", s["message_id"], "|", s["source"])
    print("category  :", result["category"])
    print("confidence:", result["confidence"])
    print("queue     :", result["queue"])
    print("escalate  :", result["escalate"])
    print("reason    :", result["escalation_reason"])
    print("-" * 40)