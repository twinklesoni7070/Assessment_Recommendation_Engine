"""Evaluate Mean Recall@10 on the provided labelled Train-Set (Gen_AI Dataset.xlsx)

Usage:
    python scripts/evaluate.py --catalogue data/shl_catalogue.csv --dataset "Gen_AI Dataset.xlsx"

Notes:
- Train-Set is in 'submission-like' format: repeated rows of (Query, Assessment_url)
- We compute Recall@10 for each unique query vs its labeled URLs, then mean.
"""

import argparse
import pandas as pd
from app.service import RecommendationService, get_signals
from app.config import settings

def mean_recall_at_k(service: RecommendationService, train_df: pd.DataFrame, k: int = 10) -> float:
    grouped = train_df.groupby("Query")["Assessment_url"].apply(list).reset_index()
    recalls = []
    for _, row in grouped.iterrows():
        q = str(row["Query"])
        relevant = set(str(u).strip() for u in row["Assessment_url"] if str(u).strip())
        sig = get_signals(q, settings.GEMINI_API_KEY, settings.GEMINI_MODEL)
        pred = service.recommend(q, top_k=k, signals=sig)["url"].tolist()
        got = sum(1 for u in pred[:k] if u in relevant)
        recall = got / max(1, len(relevant))
        recalls.append(recall)
    return float(sum(recalls) / max(1, len(recalls)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalogue", default="data/shl_catalogue.csv")
    ap.add_argument("--dataset", default="Gen_AI Dataset.xlsx")
    ap.add_argument("--k", type=int, default=10)
    args = ap.parse_args()

    service = RecommendationService.from_catalogue_csv(args.catalogue)
    train = pd.read_excel(args.dataset, sheet_name="Train-Set")
    score = mean_recall_at_k(service, train, k=args.k)
    print(f"MeanRecall@{args.k}: {score:.4f}")

if __name__ == "__main__":
    main()
