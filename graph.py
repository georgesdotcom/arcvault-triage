from langgraph.graph import StateGraph, START, END

from state import TriageState
from nodes import (
    classify_node,
    enrich_node,
    route_node,
    escalation_node,
    summarize_node,
    write_node,
)


def build_graph():
    g = StateGraph(TriageState)

    g.add_node("classify", classify_node)
    g.add_node("enrich", enrich_node)
    g.add_node("route", route_node)
    g.add_node("escalation", escalation_node)
    g.add_node("summarize", summarize_node)
    g.add_node("write", write_node)

    g.add_edge(START, "classify")
    g.add_edge(START, "enrich")
    g.add_edge(["classify", "enrich"], "route")
    g.add_edge("route", "escalation")
    g.add_edge("escalation", "summarize")
    g.add_edge("summarize", "write")
    g.add_edge("write", END)

    return g.compile()


graph = build_graph()