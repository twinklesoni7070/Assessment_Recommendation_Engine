from __future__ import annotations

import re
from typing import Tuple
import requests
from bs4 import BeautifulSoup

_URL_RE = re.compile(r"^https?://", re.IGNORECASE)

def is_url(text: str) -> bool:
    return bool(_URL_RE.match((text or "").strip()))

def fetch_url_text(url: str, timeout: int = 20) -> str:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; SHL-Recommender/1.0)"}
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    # Remove scripts/styles
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    text = soup.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()
    return text
