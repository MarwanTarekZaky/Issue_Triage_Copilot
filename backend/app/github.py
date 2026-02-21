
from __future__ import annotations
import requests
from typing import List, Dict
from app.config import settings

API = 'https://api.github.com'

def _headers():
    if not settings.github_token:
        raise RuntimeError('GITHUB_TOKEN not set')
    return { 'Authorization': f'Bearer {settings.github_token}', 'Accept':'application/vnd.github+json' }

def list_open_issues(repo: str) -> List[Dict]:
    # includes PRs; filter by pull_request field later
    out: List[Dict] = []
    page=1
    while True:
        r = requests.get(f"{API}/repos/{repo}/issues", params={'state':'open','per_page':100,'page':page}, headers=_headers(), timeout=20)
        r.raise_for_status()
        items = r.json()
        if not items: break
        out.extend(items)
        page += 1
        if page>10: break
    return out

def add_labels(repo: str, number: int, labels: List[str]):
    if settings.dry_run: return {'dry_run': True}
    r = requests.post(f"{API}/repos/{repo}/issues/{number}/labels", json={'labels': labels}, headers=_headers(), timeout=20)
    r.raise_for_status(); return r.json()

def comment(repo: str, number: int, body: str):
    if settings.dry_run: return {'dry_run': True}
    r = requests.post(f"{API}/repos/{repo}/issues/{number}/comments", json={'body': body}, headers=_headers(), timeout=20)
    r.raise_for_status(); return r.json()

def list_merged_prs(repo: str, per_page=50) -> List[Dict]:
    r = requests.get(f"{API}/repos/{repo}/pulls", params={'state':'closed','per_page':per_page}, headers=_headers(), timeout=20)
    r.raise_for_status()
    return [p for p in r.json() if p.get('merged_at')]
