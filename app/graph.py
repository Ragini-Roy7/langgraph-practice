
from langgraph.graph import StateGraph, START, END

from app.state import TriageState
from app.nodes import (
    fetch_issue_node,
    classify_issue_node,
    review_node,
    complete_node
)


def after_fetch(state):
    if state.get("error"):
        return "end"
    return "classify"


def after_classification(state):
    result = state["triage"]

    if (
        result["confidence"] < 0.65
        or result["missing_information"]
    ):
        return "review"

    return "complete"


builder = StateGraph(TriageState)

builder.add_node("fetch", fetch_issue_node)
builder.add_node("classify", classify_issue_node)
builder.add_node("review", review_node)
builder.add_node("complete", complete_node)

builder.add_edge(START, "fetch")

builder.add_conditional_edges(
    "fetch",
    after_fetch,
    {
        "classify": "classify",
        "end": END
    }
)

builder.add_conditional_edges(
    "classify",
    after_classification,
    {
        "review": "review",
        "complete": "complete"
    }
)

builder.add_edge("review", END)
builder.add_edge("complete", END)

app = builder.compile()
