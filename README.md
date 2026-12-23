# GitHub Issue Triage

A command-line issue triage assistant built with LangGraph, LangChain, and Groq. It fetches a GitHub issue, classifies it with a language model, and routes uncertain results for human review.

> **Important:** This project generates triage suggestions only. It does not create, edit, label, or close GitHub issues. Review model-generated results before acting on them.

## Contents

- [How it works](#how-it-works)
- [Features](#features)
- [Requirements](#requirements)
- [Setup](#setup)
- [Run the application](#run-the-application)
- [Triage result](#triage-result)
- [Project structure](#project-structure)
- [Smoke checks](#smoke-checks)
- [Security and limitations](#security-and-limitations)
- [Troubleshooting](#troubleshooting)

## How it works

The main workflow is defined in `app/graph.py`:

```text
START
  |
  v
Fetch GitHub issue
  | fetch error                 | issue fetched
  v                             v
 END                      Classify with Groq
                                  |
                      +-----------+-----------+
                      |                       |
           confidence < 0.65 or       confidence >= 0.65
           missing information       and no missing information
                      |                       |
                      v                       v
                Human review               Complete
```

1. The application fetches a public issue using the GitHub REST API.
2. The issue title, description, labels, and state are passed to the configured Groq model.
3. The response is validated against a Pydantic schema.
4. Results with confidence below `0.65`, or any reported missing information, are marked `needs_human_review`. Other results are marked `completed`.

The review route currently sets a status; it does not pause execution or provide an interactive approval step.

## Features

- LangGraph state machine with explicit fetch, classification, review, and completion nodes.
- Structured triage output:
  - **Category:** `bug`, `feature_request`, `documentation`, `question`, or `other`
  - **Priority:** `critical`, `high`, `medium`, or `low`
  - Summary and reasoning
  - Suggested labels and missing information
  - Model-estimated confidence from `0` to `1`
- GitHub fetch errors are returned to the CLI instead of continuing with an incomplete issue.
- Issue descriptions are limited to 4,000 characters before being sent to the model.

## Requirements

- Python 3.11 or newer
- A [Groq API key](https://console.groq.com/keys)
- Network access to the GitHub REST API and Groq API

The core workflow uses LangGraph, LangChain Core, LangChain Groq, HTTPX, Pydantic, and python-dotenv. The repository does not currently provide a populated, pinned dependency manifest; the setup below installs these packages directly.

## Setup

Run these commands from the repository root in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install langgraph langchain-core langchain-groq httpx pydantic python-dotenv
Copy-Item .env.example .env
```

If PowerShell blocks virtual-environment activation, use the Python executable directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install langgraph langchain-core langchain-groq httpx pydantic python-dotenv
```

Edit `.env` and set your key:

```dotenv
GROQ_API_KEY=your_groq_api_key
```

Keep `.env` private. It is ignored by Git; do not commit API keys.

## Run the application

```powershell
python main.py
```

Enter the GitHub owner, repository name, and issue number when prompted. For example:

```text
GitHub owner: langchain-ai
Repository name: langgraph
Issue number: 1
```

The CLI prints the issue title and URL, the structured triage result, and the final workflow status. A fetch failure is printed as a GitHub error.

## Triage result

The model returns the fields defined by `app/schemas.py`:

| Field | Description |
| --- | --- |
| `category` | One supported issue category |
| `priority` | One priority level |
| `summary` | Concise issue summary |
| `reasoning` | Explanation for the classification |
| `suggested_labels` | Labels suggested by the model |
| `missing_information` | Information needed to assess the issue |
| `confidence` | Model-estimated confidence between 0 and 1; not a calibrated probability |

The workflow status is `needs_human_review` or `completed`. It is separate from the issue's existing GitHub state.

## Project structure

```text
.
├── app/
│   ├── config.py          # Groq model configuration and API key loading
│   ├── github_client.py   # GitHub issue REST API client
│   ├── graph.py           # LangGraph workflow and routing
│   ├── nodes.py           # Fetch, classify, review, and completion nodes
│   ├── prompts.py         # Triage prompt
│   ├── schemas.py         # Validated model output schema
│   └── state.py           # Workflow state type
├── scripts/
│   └── smoke_test_groq.py # Manual Groq connectivity check
├── tests/
│   └── test_github_client.py # Manual GitHub API smoke check
├── .env.example           # Example environment configuration
├── main.py                # CLI entry point
├── demo.py                # Small LangGraph routing demo
└── triage.py              # Separate experimental Google GenAI agent
```

The standalone `triage.py` prototype uses Google GenAI rather than the Groq-backed LangGraph workflow. It requires the optional `langchain` and `langchain-google-genai` packages and a `GOOGLE_API_KEY`.

## Smoke checks

These are manual network checks, not a comprehensive automated test suite:

```powershell
python tests/test_github_client.py
python scripts/smoke_test_groq.py
```

The GitHub check fetches a fixed public issue. The Groq check requires `GROQ_API_KEY` and makes a model API call.

## Security and limitations

- The GitHub client makes unauthenticated requests. It is intended for public issues and is subject to GitHub's unauthenticated API rate limits.
- Issue content is sent to Groq for classification. Do not use this workflow with confidential or sensitive issue content unless that data handling is approved for your environment.
- Model output may be incomplete or incorrect. Confidence is a model estimate, not a guarantee of correctness.
- The application has no GitHub write integration, persistent state, web interface, or automated human-approval mechanism.
- GitHub and model API calls require network access.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `GROQ_API_KEY is missing from .env` | Confirm `.env` exists in the repository root and contains a valid `GROQ_API_KEY`. |
| GitHub returns `404` | Verify the owner, repository, and issue number. Private issues are not accessible to this unauthenticated client. |
| GitHub returns a rate-limit error | Wait for the unauthenticated API limit to reset, or add an approved authentication mechanism before using this app at higher volume. |
| Status is `needs_human_review` | The model confidence is below `0.65`, or the model reported missing information. Review the issue and result manually. |
| Groq smoke check fails | Verify the API key, network connectivity, and model availability in your Groq account. |
