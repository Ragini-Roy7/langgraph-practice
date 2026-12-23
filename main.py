from app.graph import app


if __name__ == "__main__":
    initial_state = {
        "owner": input("GitHub owner: ").strip(),
        "repo": input("Repository name: ").strip(),
        "number": int(input("Issue number: ")),
        "issue": {},
        "triage": {},
        "error": "",
        "status": ""
    }

    result = app.invoke(initial_state)

    if result.get("error"):
        print("\nGitHub error:", result["error"])

    else:
        print("\n--- ISSUE TRIAGE REPORT ---")
        print("Issue:", result["issue"]["title"])
        print("URL:", result["issue"]["url"])
        print("Triage:", result["triage"])
        print("Status:", result["status"])
