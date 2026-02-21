
# Issue Triage Copilot — GitHub/ADO + LLM‑assisted triage

A practical triage service that:
- fetches **issues / PRs** from GitHub (or Azure DevOps) via REST,
- suggests **labels / priority / assignee** using rules + semantic similarity,
- detects **duplicates** via vector search (TF‑IDF cosine),
- drafts **weekly release notes**, and
- exposes a minimal **React dashboard** to review & apply suggestions.

Runs locally (SQLite) or in Docker. Optional LLM (OpenAI) improves summaries/labels.

## Quick start (dev)
```bash
# 1) API
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# set GITHUB_TOKEN and REPO (owner/name) or ADO settings, then
uvicorn app.main:app --reload --port 8095

# 2) Web
cd ../frontend
npm i
npm run dev   # http://localhost:5178
```

## Docker Compose
```bash
docker compose up --build -d
# API: http://localhost:8095/docs
# Web: http://localhost:5178
```

## Endpoints (high level)
- `POST /api/triage/run` → fetch open issues/PRs, compute suggestions (stored in SQLite)
- `GET  /api/triage/items` → list pending triage suggestions
- `POST /api/triage/apply` → apply suggestions (labels/comment) back to GitHub (dry‑run by default)
- `POST /api/release-notes/weekly` → return markdown draft of latest merged PRs

## Configuration
`backend/.env`:
```
GITHUB_TOKEN=ghp_xxx
REPO=owner/name
# or ADO (alternative input)
ADO_ORG=
ADO_PROJECT=
ADO_PAT=
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
DRY_RUN=true
```

> If `DRY_RUN=true`, the service **will not** mutate remote issues—safe for demos.

## What’s inside
```
Issue_Triage_Copilot/
  backend/
    app/
      main.py           # FastAPI app + routes
      config.py         # env settings
      store.py          # SQLite models (SQLAlchemy)
      github.py         # GitHub REST wrappers
      triage.py         # dedupe + label/priority suggestions
      release.py        # weekly release notes generator
    requirements.txt
    Dockerfile
    .env.example
  frontend/            # Vite + React compact dashboard
    src/...
    Dockerfile
  docker-compose.yml
  .github/workflows/cron.yml   # optional: nightly triage job hitting /api/triage/run
  README.md
```
