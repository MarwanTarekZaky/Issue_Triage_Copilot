
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
from app.config import settings
from app.store import init_db, SessionLocal, TriageItem
from app.github import list_open_issues, add_labels, comment, list_merged_prs
from app.triage import build_suggestions
from app.release import weekly_notes

app = FastAPI(title="Issue Triage Copilot", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
init_db()

class ApplyRequest(BaseModel):
    numbers: List[int]
    action: str = 'labels' # labels or comment

@app.post('/api/triage/run')
def triage_run():
    if not settings.repo:
        raise HTTPException(400, 'REPO not configured')
    issues = list_open_issues(settings.repo)
    suggestions = build_suggestions(issues)
    with SessionLocal() as s:
        for it in issues:
            if 'pull_request' in it: continue
            sug = suggestions.get(it['number'])
            if not sug: continue
            item = TriageItem(platform='github', number=it['number'], title=it['title'], body=it.get('body') or '', url=it['html_url'], suggestions=sug)
            s.add(item)
        s.commit()
    return { 'count': len(suggestions) }

@app.get('/api/triage/items')
def triage_items():
    with SessionLocal() as s:
        rows = s.query(TriageItem).filter(TriageItem.applied==False).order_by(TriageItem.id.desc()).limit(200).all()
        return [ { 'id': r.id, 'number': r.number, 'title': r.title, 'url': r.url, 'suggestions': r.suggestions } for r in rows ]

@app.post('/api/triage/apply')
def triage_apply(req: ApplyRequest):
    if not settings.repo:
        raise HTTPException(400, 'REPO not configured')
    results = {}
    with SessionLocal() as s:
        rows = s.query(TriageItem).filter(TriageItem.number.in_(req.numbers)).all()
        for r in rows:
            sug = r.suggestions or {}
            if req.action=='labels' and sug.get('labels'):
                results[r.number] = add_labels(settings.repo, r.number, sug['labels'])
            elif req.action=='comment':
                body = f"Suggested priority: {sug.get('priority','P2')}\nDuplicates: {', '.join(map(str,sug.get('duplicates',[]))) or 'none'}"
                results[r.number] = comment(settings.repo, r.number, body)
            r.applied = True
        s.commit()
    return results

@app.post('/api/release-notes/weekly')
def notes_weekly():
    if not settings.repo:
        raise HTTPException(400, 'REPO not configured')
    prs = list_merged_prs(settings.repo)
    return { 'markdown': weekly_notes(prs) }

@app.get('/health')
def health():
    return {'ok': True, 'dry_run': settings.dry_run}
