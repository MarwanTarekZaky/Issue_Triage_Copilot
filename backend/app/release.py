
from __future__ import annotations
from typing import List, Dict
from datetime import datetime, timedelta, timezone

def weekly_notes(prs: List[Dict], now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    recent = [p for p in prs if p.get('merged_at') and datetime.fromisoformat(p['merged_at'].replace('Z','+00:00')) >= week_ago]
    lines = ["# Weekly Release Notes", ""]
    if not recent:
        lines += ["(No merged PRs this week)"]
        return "\n".join(lines)
    lines += ["## Merged Pull Requests", ""]
    for p in recent:
        lines.append(f"- {p['title']} (#{p['number']}) — by {p['user']['login']}")
    return "\n".join(lines)
