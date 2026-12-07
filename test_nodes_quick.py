from nodes import escalation_node

s = {
    "message": "We were charged $750 twice",
    "category": "billing",
    "confidence": 0.92,
    "entities": ["$750"],
}
print(escalation_node(s))
