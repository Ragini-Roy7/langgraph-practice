from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    question: str
    answer: str

def check(state):
    return {}

def github(state):
    return {"answer": "I would call the GitHub tool"}

def direct(state):
    return {"answer": "I can answer directly"}

def route(state):
    return "github" if "issue" in state["question"].lower() else "direct"

g = StateGraph(State)
g.add_node("check", check)
g.add_node("github", github)
g.add_node("direct", direct)
g.add_edge(START, "check")
g.add_conditional_edges("check", route, ["github", "direct"])
g.add_edge("github", END)
g.add_edge("direct", END)

app = g.compile()
print(app.invoke({"question": "What is RAG?"})["answer"])

