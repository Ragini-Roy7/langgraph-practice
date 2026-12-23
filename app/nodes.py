
from app.config import get_llm
from app.github_client import fetch_github_issue
from app.prompts import triage_prompt
from app.schemas import TriageResult


def fetch_issue_node(state):
    try:
        issue = fetch_github_issue(
            state["owner"],
            state["repo"],
            state["number"]
        )
        return {"issue": issue}

    except Exception as error:
        return {"error": str(error)}


def classify_issue_node(state):
    llm = get_llm()

    # structured_llm = llm.with_structured_output(TriageResult)
    structured_llm = llm.with_structured_output(
    TriageResult,
    method="json_mode"
)

    chain = triage_prompt | structured_llm

    result = chain.invoke({
        "title": state["issue"]["title"],
        "body": state["issue"]["body"],
        "labels": state["issue"]["labels"],
        "state": state["issue"]["state"]
    })

    return {"triage": result.model_dump()}


def review_node(state):
    return {"status": "needs_human_review"}


def complete_node(state):
    return {"status": "completed"}
