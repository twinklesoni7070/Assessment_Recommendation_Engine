"""Generate submission CSV for the unlabeled Test-Set (Gen_AI Dataset.xlsx)

Required format (Appendix 3):
Query, Assessment_url
Query1, url1
Query1, url2
...

Usage:
    python scripts/generate_submission_csv.py --catalogue data/shl_catalogue.csv --dataset "Gen_AI Dataset.xlsx" --out submission.csv
"""

import argparse
import pandas as pd
from app.service import RecommendationService, get_signals
from app.config import settings

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalogue", default="data/shl_catalogue.csv")
    ap.add_argument("--dataset", default="Gen_AI Dataset.xlsx")
    ap.add_argument("--out", default="submission.csv")
    ap.add_argument("--k", type=int, default=10)
    args = ap.parse_args()

    service = RecommendationService.from_catalogue_csv(args.catalogue)
    test = pd.read_excel(args.dataset, sheet_name="Test-Set")
    rows = []
    for q in test["Query"].tolist():
        q = str(q)
        sig = get_signals(q, settings.GEMINI_API_KEY, settings.GEMINI_MODEL)
        rec_df = service.recommend(q, top_k=min(max(1, args.k), 10), signals=sig)
        for url in rec_df["url"].tolist():
            rows.append({"Query": q, "Assessment_url": url})
    out = pd.DataFrame(rows)
    out.to_csv(args.out, index=False)
    print(f"Wrote {len(out)} rows to {args.out}")

if __name__ == "__main__":
    main()
