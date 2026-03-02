from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .llm import QuerySignals

def build_text(df: pd.DataFrame) -> pd.Series:
    cols = ["name","description","test_type","remote_support","adaptive_support"]
    for c in cols:
        if c not in df.columns:
            df[c] = ""
    txt = (
        df["name"].astype(str) + " " +
        df["test_type"].astype(str) + " " +
        df["description"].astype(str) + " " +
        "remote_" + df["remote_support"].astype(str) + " " +
        "adaptive_" + df["adaptive_support"].astype(str)
    )
    return txt.str.replace(r"\s+"," ", regex=True).str.strip().str.lower()

def primary_group(test_type_str: str) -> str:
    """Map catalogue test_type to a coarse group for balancing."""
    t = (test_type_str or "").lower()
    # hard-skill leaning
    if "knowledge" in t or "skills" in t or "ability" in t or "aptitude" in t:
        return "hard"
    # soft-skill leaning
    if "personality" in t or "behavior" in t or "behaviour" in t or "competenc" in t:
        return "soft"
    # situational judgement often soft-ish
    if "situational" in t or "bi" in t or "sjt" in t:
        return "soft"
    return "other"

@dataclass
class TFIDFRecommender:
    df: pd.DataFrame
    vectorizer: TfidfVectorizer
    matrix: any

    @classmethod
    def fit(cls, df: pd.DataFrame) -> "TFIDFRecommender":
        text = build_text(df)
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1,2), min_df=1)
        mat = vec.fit_transform(text.tolist())
        return cls(df=df, vectorizer=vec, matrix=mat)

    def rank(self, query: str) -> np.ndarray:
        qv = self.vectorizer.transform([query.strip().lower()])
        sims = cosine_similarity(qv, self.matrix).flatten()
        return sims

def diversify_indices(sorted_idxs: List[int], df: pd.DataFrame, signals: QuerySignals, k: int) -> List[int]:
    """Ensure a balanced mix when signals indicate both hard & soft are needed."""
    if not (signals.needs_hard and signals.needs_soft):
        return sorted_idxs[:k]

    hard_bucket, soft_bucket, other_bucket = [], [], []
    for idx in sorted_idxs:
        g = primary_group(df.loc[idx, "test_type"])
        if g == "hard":
            hard_bucket.append(idx)
        elif g == "soft":
            soft_bucket.append(idx)
        else:
            other_bucket.append(idx)

    out = []
    # alternate hard/soft to keep balance
    hi = si = oi = 0
    while len(out) < k and (hi < len(hard_bucket) or si < len(soft_bucket) or oi < len(other_bucket)):
        if hi < len(hard_bucket):
            out.append(hard_bucket[hi]); hi += 1
            if len(out) >= k: break
        if si < len(soft_bucket):
            out.append(soft_bucket[si]); si += 1
            if len(out) >= k: break
        if oi < len(other_bucket):
            out.append(other_bucket[oi]); oi += 1

    # fill remaining with best leftovers (dedup)
    seen = set(out)
    for idx in sorted_idxs:
        if len(out) >= k: break
        if idx not in seen:
            out.append(idx); seen.add(idx)
    return out[:k]
