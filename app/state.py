
from typing import TypedDict


class TriageState(TypedDict):
    owner: str
    repo: str
    number: int
    issue: dict
    triage: dict
    error: str
    status: str
