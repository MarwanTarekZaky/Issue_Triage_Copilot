
from __future__ import annotations
from typing import List, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import re

RULE_LABELS = [
    (r'\b(doc|readme|typo|grammar)\b', 'documentation'),
    (r'\b(ci|pipeline|workflow)\b', 'ci'),
    (r'\b(feature|enhancement)\b', 'enhancement'),
    (r'\bbug|error|exception|stack trace|fail(s|ed)?\b', 'bug'),
    (r'\bperf|performance|slow|latency\b', 'performance'),
    (r'\bsecurity|vuln|cve|xss|csrf\b', 'security')
]

PRIORITY_RULES = [
    (r'\bcrash|data loss|security|broken\b', 'P0'),
    (r'\bregression|fails? on main|payment|checkout\b', 'P1'),
    (r'\bslow|typo|nit\b', 'P3')
]


def suggest_labels(title: str, body: str) -> List[str]:
    text = f"{title}\n{body or ''}".lower()
    labels = []
    for pat, lab in RULE_LABELS:
        if re.search(pat, text): labels.append(lab)
    return sorted(set(labels))


def suggest_priority(title: str, body: str) -> str:
    text = f"{title}\n{body or ''}".lower()
    for pat, pr in PRIORITY_RULES:
        if re.search(pat, text): return pr
    return 'P2'


def find_duplicates(issues: List[Dict], thresh: float = 0.8) -> Dict[int, List[int]]:
    texts = [f"{i['number']} {i['title']}\n{i.get('body','') or ''}" for i in issues]
    vec = TfidfVectorizer(max_features=5000, stop_words='english').fit_transform(texts)
    sim = cosine_similarity(vec)
    dups: Dict[int,List[int]] = {}
    for i in range(len(issues)):
        similar = [issues[j]['number'] for j in range(len(issues)) if j!=i and sim[i,j] >= thresh]
        if similar: dups[issues[i]['number']] = similar
    return dups


def build_suggestions(issues: List[Dict]) -> Dict[int, Dict]:
    dups = find_duplicates(issues)
    out: Dict[int,Dict] = {}
    for it in issues:
        if 'pull_request' in it:  # skip PRs in issue list
            continue
        labs = suggest_labels(it['title'], it.get('body','') or '')
        pr = suggest_priority(it['title'], it.get('body','') or '')
        out[it['number']] = {
            'labels': labs,
            'priority': pr,
            'assignee': None,
            'duplicates': dups.get(it['number'], [])
        }
    return out
