# AI PR Reviewer

AI-assisted pull request reviewer with guardrails, evals, and human approval.

## Why this repo exists

Most teams now use AI in the development workflow, but trust is still the hard part. This project aims to show that AI can help with code review when it is constrained, explainable, and reviewed by a human before anything is posted.

## MVP

- Accept a GitHub PR URL or webhook payload
- Fetch the diff, changed files, and commit context
- Summarize what changed in plain English
- Flag risky areas such as auth, billing, migrations, and public APIs
- Suggest tests and missing edge cases
- Draft a review comment, but require human approval before posting

## Build plan

### Phase 1: Core workflow

- Parse PR data from GitHub
- Chunk large diffs into model-friendly sections
- Generate a summary and risk notes
- Store run history and output artifacts

### Phase 2: Guardrails

- Add a configuration file for review rules
- Add prompt/version tracking
- Add confidence labels and failure handling
- Add an approval gate before any comment is posted

### Phase 3: Evals and quality

- Build a small evaluation set of sample PRs
- Measure summary quality, false positives, and missed risks
- Compare AI review output against human review notes
- Log which prompts and repo settings work best

### Phase 4: Product polish

- Simple dashboard for run history
- Repo-specific review profiles
- Support for markdown comments and action items
- Exportable demo report for interviews

## Stretch goals

- GitHub app installation flow
- Status checks on PRs
- Multi-model support
- Optional code ownership routing

## What success looks like

- It reviews a real PR end to end
- The output is useful without being noisy
- The repo shows practical AI engineering, not just prompt demos
- There is clear evidence of evaluation and human oversight

## Notes for v1

Focus on being reliable first. A smaller system that gives useful review guidance is better than a flashy agent that overpromises.
