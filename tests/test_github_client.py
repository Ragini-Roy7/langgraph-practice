from app.github_client import fetch_github_issue

issue = fetch_github_issue(
    owner="langchain-ai",
    repo="langgraph",
    number=1
)

print("\n--- GITHUB ISSUE ---")
print(issue)