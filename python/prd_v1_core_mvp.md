# PRD: GitHub Issue Closure Checklist Enforcer

## 1. Overview & Goal
When an issue is closed in a GitHub repository, contributors sometimes close it without completing required steps (such as verification, documentation, or linked fixes).

**Goal:** Build a Python tool that automatically checks every closed GitHub issue against a defined checklist. If the issue fails the checklist, the tool automatically reopens the issue and explains what is missing.

---

## 2. Scope

### MVP (Version 1)
- Detect when an issue is `closed` in a target GitHub repository.
- Evaluate the issue against a configurable checklist (starting with Markdown checkboxes in the issue body and/or basic issue metadata checks).
- If all checks pass: leave the issue closed.
- If any check fails:
  - Reopen the issue automatically via the GitHub REST API.
  - Post a comment on the issue listing the failed checklist items.
- Load configuration (checklist rules, repo settings) from a config file (e.g., `checklist.yml` or `config.json`) and secrets from environment variables.

### Stretch Goals (Later)
- Support multiple repositories or organization-wide rules.
- Allow a maintainer override/bypass label (e.g., `skip-checklist`) or skip when closed as `not_planned` / duplicate.
- Check for linked Pull Requests, required labels, or assigned owners.
- Add a summary dashboard or metrics log (how often issues are reopened and why).

---

## 3. Functional Requirements

### User / System Flow
1. **Trigger:** A user closes a GitHub issue (`issues` event with `action == "closed"`).
2. **Fetch & Parse:** The Python service/script reads the issue payload (title, body, labels, state reason, author, comments if needed).
3. **Checklist Validation:**
   - Parse task list items in the issue body (e.g., `- [x] Done` vs `- [ ] Pending`).
   - Verify required rules defined in config, such as:
     - All checklist items present in the issue body must be checked (`- [x]`).
     - *(Optional rule)* A minimum checklist template must exist in the issue body so empty issues don't pass accidentally.
     - *(Optional rule)* Required labels or an assignee must be present.
4. **Decision & Action:**
   - **Pass:** Log success and take no further action (or optionally add a `checklist-passed` label).
   - **Fail:**
     1. Reopen the issue via GitHub API (`PATCH /repos/{owner}/{repo}/issues/{issue_number}` with `state: "open"`).
     2. Post a helpful comment explaining which checklist items failed so the user knows how to resolve them before closing again.

### Edge Cases & Error Handling
- **No checklist in issue body:** Decide via config whether an issue with zero checkboxes passes or fails (recommended default: fail if a checklist template is expected, or allow bypass via a label).
- **Empty or `None` issue body:** Handle safely without crashing (`body or ""`).
- **Closed as `not_planned` / duplicate:** Configurable option to skip enforcement when `state_reason == "not_planned"`.
- **API rate limits / network failures:** Catch HTTP errors, log status codes clearly, and exit with a non-zero status (or return 500 in webhook mode) without leaking tokens.
- **Avoid infinite loops:** Only trigger on `action == "closed"`; reopening (`state: "open"`) will not re-trigger the close handler.

---

## 4. Tech Stack & Architecture

### Language & Libraries
- **Language:** Python 3.11+
- **HTTP / GitHub API:** `requests` or `PyGithub`
- **Config & Env:** `pyyaml` (or built-in `json`), `python-dotenv`
- **Testing:** `pytest` (using mocked GitHub event payloads)

### Execution Mode Options (Choose One for MVP)
1. **Option A — GitHub Actions + Python Script (Recommended for MVP)**
   - Triggered directly by `.github/workflows/issue-checklist.yml` on `issues: types: [closed]`.
   - Uses built-in `GITHUB_TOKEN` (no external server or hosting required).
2. **Option B — Webhook Server (FastAPI / Flask)**
   - Python web server listening for GitHub `issues` webhooks.
   - Verifies GitHub webhook HMAC signature (`X-Hub-Signature-256`) before processing.
   - Good practice for building and deploying a Python backend service.

### Proposed Project Structure
```text
issue-checklist-bot/
├── src/
│   ├── main.py            # Entry point (CLI/Action runner or webhook handler)
│   ├── checker.py         # Pure checklist parsing & validation logic
│   └── github_client.py   # GitHub API calls (reopen issue, post comment)
├── tests/
│   └── test_checker.py    # Unit tests for checklist rules and edge cases
├── checklist.yml          # Configurable checklist rules
├── .env.example           # Example environment variables (never commit real tokens)
├── requirements.txt
└── README.md
```

---

## 5. Milestones & Task Split (2 Developers)

| Milestone | Description | Suggested Owner |
| :--- | :--- | :--- |
| **M1: Checklist Engine** | Build `checker.py` to parse issue bodies/metadata against rules and return pass/fail + failure reasons, plus `pytest` unit tests. | Developer A |
| **M2: GitHub API Client** | Build `github_client.py` to authenticate via token, reopen an issue, and post formatted feedback comments. | Developer B |
| **M3: Integration & Trigger** | Wire `main.py` to GitHub Actions workflow (or FastAPI webhook endpoint) and test end-to-end on a test repository. | Both |
| **M4: Polish & Docs** | Add `checklist.yml` config support, edge-case handling (`not_planned`, empty body, bypass label), and `README.md`. | Both |

---

## 6. Success Criteria
- Closing an issue with unchecked items (`- [ ]`) automatically reopens it within seconds and posts a clear comment listing the incomplete items.
- Closing an issue with all required checklist items completed keeps it closed without errors.
- Core checklist validation logic is covered by automated unit tests (`pytest`).
- No API tokens or secrets are hardcoded in the repository.

---

## 7. Open Decisions to Finalize Together
1. **What defines the checklist?** Markdown checkboxes inside the issue body (`- [ ]` / `- [x]`), specific required labels/linked PRs, or both?
2. **How will it run?** GitHub Actions running a Python script (simpler setup) or a hosted Python webhook server (FastAPI/Flask)?
3. **Should `not_planned` or labeled issues (e.g., `wontfix` / `duplicate`) skip the checklist?**
