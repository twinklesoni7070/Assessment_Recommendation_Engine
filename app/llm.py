from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import re

@dataclass
class QuerySignals:
    # Whether query seems to require technical (hard skill) assessments
    needs_hard: bool
    # Whether query seems to require soft skill/personality assessments
    needs_soft: bool
    # Extracted key skills/keywords
    keywords: List[str]

HARD_HINTS = [
    "python","java","javascript","sql","coding","developer","engineer","data structures","algorithms",
    "cloud","aws","azure","gcp","devops","linux","testing","qa","automation","api","backend","frontend"
]
SOFT_HINTS = [
    "collaborat","stakeholder","communication","team","leadership","personality","behavior","behaviour",
    "empathy","customer","sales","management","conflict","adapt","problem solving","analyst"
]

def heuristic_signals(query: str) -> QuerySignals:
    q = (query or "").lower()
    needs_hard = any(h in q for h in HARD_HINTS)
    needs_soft = any(s in q for s in SOFT_HINTS)
    # crude keyword extraction: keep word tokens >=3 chars
    toks = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", q)
    # de-dup preserve order
    seen = set()
    kws = []
    for t in toks:
        if t not in seen:
            kws.append(t)
            seen.add(t)
    return QuerySignals(needs_hard=needs_hard, needs_soft=needs_soft, keywords=kws[:25])

def gemini_signals(query: str, api_key: str, model: str) -> QuerySignals:
    """Optional Gemini-based query understanding.
    If Gemini isn't installed or errors occur, caller should fall back to heuristics.
    """
    import google.generativeai as genai  # type: ignore
    genai.configure(api_key=api_key)
    prompt = (
        "You are helping choose pre-employment assessments.\n"
        "Given the query/JD, extract: (1) whether hard skills testing is needed, "
        "(2) whether soft skills/personality testing is needed, "
        "(3) a list of up to 20 keywords/skills.\n"
        "Return ONLY valid JSON with keys: needs_hard (bool), needs_soft (bool), keywords (array of strings).\n\n"
        f"QUERY:\n{query}"
    )
    resp = genai.GenerativeModel(model).generate_content(prompt)
    text = resp.text or ""
    # parse JSON robustly
    import json, re
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError("Gemini did not return JSON")
    obj = json.loads(m.group(0))
    return QuerySignals(
        needs_hard=bool(obj.get("needs_hard", False)),
        needs_soft=bool(obj.get("needs_soft", False)),
        keywords=[str(x) for x in (obj.get("keywords") or [])][:25],
    )
