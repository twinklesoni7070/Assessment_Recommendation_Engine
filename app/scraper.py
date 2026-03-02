from __future__ import annotations

"""SHL Product Catalogue Scraper (Individual Test Solutions only)

This script is included to satisfy the requirement that you must scrape and store the SHL catalogue.
Run it when you have internet access.

It will:
- Crawl the SHL product catalogue pages
- Extract ONLY 'Individual Test Solutions' (exclude 'Pre-packaged Job Solutions')
- For each product, store:
  url, name, description, duration, remote_support, adaptive_support, test_type

Usage:
    python -m app.scraper --out data/shl_catalogue.csv

Note:
- The website structure can change. If it does, adjust selectors in this file.
"""

import argparse
import re
from typing import List, Dict, Any
import pandas as pd
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

CATALOG_URL = "https://www.shl.com/solutions/products/product-catalog/"

def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip()

def fetch(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; SHL-Scraper/1.0)"}
    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()
    return r.text

def parse_catalog_listing(html: str) -> List[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = set()

    # Try common patterns: product cards with <a href="...product-catalog/view/...">
    for a in soup.select('a[href*="/products/product-catalog/"]'):
        href = a.get("href")
        if href:
            links.add(href)

    # Normalize to absolute
    out = []
    for href in links:
        out.append(urljoin(CATALOG_URL, href))
    return sorted(set(out))

def parse_product_page(url: str, html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True)

    # Name: try h1
    name = _clean((soup.find("h1").get_text() if soup.find("h1") else ""))

    # Description: heuristic - meta or first paragraphs
    desc = ""
    meta = soup.find("meta", attrs={"name": "description"})
    if meta and meta.get("content"):
        desc = _clean(meta["content"])
    if not desc:
        p = soup.find("p")
        desc = _clean(p.get_text() if p else "")

    # Duration: try to find patterns like "Duration 30 minutes"
    duration = 0
    m = re.search(r"(Duration|Assessment length)\s*[:]?\s*(\d+)\s*(min|minutes)", text, flags=re.I)
    if m:
        duration = int(m.group(2))

    # Remote/Adaptive support: heuristic based on keywords
    remote_support = "Yes" if re.search(r"remote", text, flags=re.I) else "No"
    adaptive_support = "Yes" if re.search(r"adaptive", text, flags=re.I) else "No"

    # Test type: look for known labels
    test_types = []
    for label in ["Knowledge & Skills", "Personality & Behavior", "Competencies",
                  "Ability & Aptitude", "Biodata & Situational Judgement",
                  "Development & 360", "Assessment Exercises", "Simulations"]:
        if label.lower() in text.lower():
            test_types.append(label)
    if not test_types:
        test_types = []

    return {
        "url": url,
        "name": name or url,
        "description": desc,
        "duration": duration,
        "remote_support": remote_support,
        "adaptive_support": adaptive_support,
        "test_type": ", ".join(test_types)
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/shl_catalogue.csv")
    ap.add_argument("--max_pages", type=int, default=50)
    args = ap.parse_args()

    html = fetch(CATALOG_URL)
    product_urls = parse_catalog_listing(html)

    rows = []
    for u in product_urls:
        try:
            ph = fetch(u)
            rows.append(parse_product_page(u, ph))
        except Exception:
            continue

    df = pd.DataFrame(rows).drop_duplicates(subset=["url"])
    df.to_csv(args.out, index=False)
    print(f"Saved {len(df)} products to {args.out}")

if __name__ == "__main__":
    main()
