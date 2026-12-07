from graph import graph

messages = [
    "We were charged $750 twice on invoice #123",
    "The app crashes when I open settings",
    "hello there",
]

for m in messages:
    result = graph.invoke({"message": m})
    print("MESSAGE   :", m)
    print("category  :", result.get("category"))
    print("confidence:", result.get("confidence"))
    print("queue     :", result.get("queue"))
    print("escalate  :", result.get("escalate"))
    print("reason    :", result.get("escalation_reason"))
    print("summary   :", result.get("summary"))
    print("-" * 40)