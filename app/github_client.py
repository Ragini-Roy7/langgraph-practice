import httpx


def fetch_github_issue(owner: str, repo: str, number: int) -> dict:
    """Fetch a GitHub issue using the REST API."""

    url = f"https://api.github.com/repos/{owner}/{repo}/issues/{number}"

    try:
        response = httpx.get(url, timeout=10.0)
        response.raise_for_status()

    except httpx.HTTPStatusError as error:
        raise RuntimeError(
            f"GitHub API error: {error.response.status_code}"
        ) from error

    except httpx.RequestError as error:
        raise RuntimeError("Unable to connect to GitHub.") from error

    data = response.json()

    return {
        "number": data["number"],
        "title": data["title"],
        "body": (data.get("body") or "")[:4000],
        "state": data["state"],
        "labels": [label["name"] for label in data["labels"]],
        "url": data["html_url"]
    }