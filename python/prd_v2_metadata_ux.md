# PRD (Practice 2): GitHub Issue Closure Checklist Enforcer — Metadata & UX Edition

## 1. Overview & Goal
When an issue is closed in a GitHub repository, contributors may close it prematurely—leaving checklist items unchecked, keeping `in-progress` or `blocked` labels attached, forgetting an assignee, or closing without a linked fix.

**Goal:** Build a Python automation tool that validates every closed GitHub issue against both **checklist items** and **issue metadata rules**. If validation fails, the tool automatically reopens the issue and provides clear, non-spammy feedback directly on the issue.

---

## 2. Scope

### MVP (Version 1)
- Listen for issue `closed` events (`issues` event with `action == "closed"`).
- Validate both **body checklist rules** and **metadata rules** defined in `checklist.yml`.
- Support **label-based rule profiles** (e.g., stricter rules for `bug`, lighter rules for `docs`).
- Skip enforcement cleanly when closed as `not_planned` / `duplicate` (configurable) or when an optional bypass label (e.g., `skip-checklist`) is present.
- On **failure**:
  - Reopen the issue automatically via the GitHub REST API.
  - Add a status label (e.g., `checklist-failed`).
  - Create or update a single bot comment (`<!-- checklist-bot -->`) with a pass/fail table, exact fix steps, and `@mention` of the user who closed the issue.
- On **pass**:
  - Keep the issue closed.
  - Remove `checklist-failed` if present.
  - If a previous bot comment exists, update it to show **All checks passed**.

### Stretch Goals (Later)
- Multi-repository / organization-level enforcement.
- Local CLI `--dry-run` testing mode for offline rule verification.
- Metrics/audit log tracking common failure reasons and bypass usage.

---

## 3. Functional Requirements

### A. Checklist & Content Rules
1. **Markdown Task List Check:** Parse `- [x]` and `- [ ]` items in the issue body; fail if any required checkbox remains unchecked.
2. **Required Section Heading (Configurable):** Optionally verify that a heading such as `## Closure Checklist` exists so checklists cannot be bypassed by deleting the section.

### B. Metadata Rules
1. **Forbidden Labels:** Block closure if any disallowed label is still attached (e.g., `blocked`, `in-progress`, `needs-triage`).
2. **Required Labels:** Enforce specific required labels (e.g., `verified`) and/or require at least one category label from a configured group (e.g., `bug`, `feature`, `docs`).
3. **Assignee Requirement:** Require at least one assignee when an issue is closed as `completed`.
4. **Linked Merged Pull Request:** Query the GitHub Issue Timeline/Events API to verify a merged PR is linked to the issue (configurable globally or per label profile).
5. **Rule Profiles by Label:** Allow different rule sets depending on issue labels (for example, `docs` issues only require checked boxes, while `bug` issues also require a linked merged PR and no forbidden labels).

### C. GitHub UX & Reopen Flow
1. **Single-Comment Upsert (Zero Spam):**
   - Include a hidden HTML marker (`<!-- checklist-bot -->`) in the bot's comment body.
   - Search existing issue comments for this marker:
     - If found, update (`PATCH`) the existing comment.
     - If not found, create (`POST`) a new comment.
   - When a previously failed issue passes on retry, update the same comment to confirm all checks passed.
2. **Actionable Pass/Fail Table:**
   - Render a clean Markdown table listing each evaluated rule (`Checklist Items`, `Forbidden Labels`, `Required Labels`, `Assignee`, `Linked PR`), its status (`Passed` / `Failed`), and the exact next action needed to fix it.
3. **Tag the Closer:**
   - `@mention` the GitHub user (`sender.login`) who closed the issue so they receive a direct notification explaining why it reopened.
4. **Status Label Sync:**
   - Automatically add `checklist-failed` when an issue is reopened.
   - Automatically remove `checklist-failed` once the issue passes validation.

### D. Edge Cases & Error Handling
- **Empty or `None` issue body:** Safely normalize with `body or ""` before parsing.
- **Close-reason awareness:** Respect `state_reason` (skip checks for `not_planned` or `duplicate` when configured).
- **Avoid infinite loops:** Only react to `action == "closed"`; reopening (`state: "open"`) and editing comments do not re-trigger the workflow.
- **API errors & rate limits:** Catch HTTP/network errors, log clear diagnostic info without exposing tokens, and fail safely.

---

## 4. Tech Stack & Project Structure

### Stack
- **Language:** Python 3.11+
- **GitHub API:** `requests` or `PyGithub` (REST API for issues, labels, comments, and timeline events)
- **Config & Env:** `pyyaml`, `python-dotenv`
- **Testing:** `pytest` with mocked GitHub webhook/Action event payloads
- **Execution Mode:** GitHub Actions (`issues: types: [closed]`) **or** FastAPI/Flask webhook server (with `X-Hub-Signature-256` HMAC verification)

### Proposed Layout
```text
issue-checklist-bot/
├── src/
│   ├── main.py            # Entry point (GitHub Action runner or webhook handler)
│   ├── config.py          # Load & validate checklist.yml and label profiles
│   ├── checker.py         # Evaluate checklist + metadata rules -> structured results
│   ├── formatter.py       # Build Markdown pass/fail table + @mention comment body
│   └── github_client.py   # Reopen issue, sync labels, upsert comment, fetch timeline PRs
├── tests/
│   ├── test_checker.py    # Unit tests for metadata, profiles, and checkbox rules
│   └── test_formatter.py  # Unit tests for single-comment output formatting
├── checklist.yml          # Rule definitions & label profiles
├── .env.example           # Sample env vars (tokens never committed)
├── requirements.txt
└── README.md
```

---

## 5. Milestones & Task Split (2 Developers)

| Milestone | Scope | Suggested Owner |
| :--- | :--- | :--- |
| **M1: Rules & Config Engine** | Implement `config.py` and `checker.py` (checkboxes, forbidden/required labels, assignee, label profiles) + `pytest` suite. | Developer A |
| **M2: GitHub Client & UX** | Implement `github_client.py` and `formatter.py` (reopen issue, timeline PR check, single-comment upsert with `<!-- checklist-bot -->`, `@mention`, status label sync). | Developer B |
| **M3: Trigger & Integration** | Wire `main.py` via GitHub Actions workflow or FastAPI webhook server and test end-to-end on a sandbox repository. | Both |
| **M4: Edge Cases & Docs** | Add `not_planned` / bypass-label handling, error logging, and `README.md` setup guide. | Both |

---

## 6. Success Criteria
- Closing an issue with a forbidden label, missing assignee, missing linked PR (when required), or unchecked box automatically reopens the issue and syncs `checklist-failed`.
- Repeated failures edit the single `<!-- checklist-bot -->` comment instead of posting duplicate comments, and `@mention` the closer with actionable fix steps.
- Fixing the issues and closing again removes `checklist-failed`, updates the bot comment to passed, and leaves the issue closed.
- Core rule evaluation and comment formatting pass `pytest` unit tests without live API calls.
