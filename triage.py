import httpx
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool

load_dotenv()
import os, getpass
if not os.getenv('GOOGLE_API_KEY'):
    os.environ['GOOGLE_API_KEY'] = getpass.getpass('Paste key: ').strip()

@tool
def get_issue(owner: str, repo: str, number: int) -> dict:
    """Get the details of one GitHub issue."""
    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{number}"
    try:
        r = httpx.get(url, timeout=10)
    except httpx.RequestError:
        return {"error": "Could not reach GitHub"}
    if r.status_code != 200:
        return {"error": f"GitHub returned {r.status_code}"}
    data = r.json()
    return {
        "title": data["title"],
        "body": (data["body"] or "")[:2000],
        "state": data["state"],
        "labels": [label["name"] for label in data["labels"]],
    }

agent = create_agent(
    model="google_genai:gemini-3.8-flash",
    tools=[get_issue],
    system_prompt="Triage GitHub issues. Give a summary, type and priority with a reason. Never invent issue details.",
)

question = input("Ask: ")
result = agent.invoke({"messages": [{"role": "user", "content": question}]})
print(result["messages"][-1].text)
