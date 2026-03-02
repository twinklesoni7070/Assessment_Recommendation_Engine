from __future__ import annotations

from dataclasses import dataclass
from typing import List
import pandas as pd
import numpy as np

from .catalogue import Catalogue
from .recommender import TFIDFRecommender, diversify_indices
from .llm import QuerySignals, heuristic_signals, gemini_signals

@dataclass
class RecommendationService:
    catalogue: Catalogue
    model: TFIDFRecommender

    @classmethod
    def from_catalogue_csv(cls, path: str) -> "RecommendationService":
        cat = Catalogue.load_csv(path)
        model = TFIDFRecommender.fit(cat.df)
        return cls(catalogue=cat, model=model)

    def recommend(self, query_text: str, top_k: int, signals: QuerySignals) -> pd.DataFrame:
        sims = self.model.rank(query_text)
        order = np.argsort(-sims).tolist()
        # diversify if needed
        final_idxs = diversify_indices(order, self.catalogue.df, signals, top_k)
        out = self.catalogue.df.loc[final_idxs].copy()
        out["score"] = [float(sims[i]) for i in final_idxs]
        return out

def get_signals(query_text: str, gemini_api_key: str | None, gemini_model: str) -> QuerySignals:
    if gemini_api_key:
        try:
            return gemini_signals(query_text, api_key=gemini_api_key, model=gemini_model)
        except Exception:
            return heuristic_signals(query_text)
    return heuristic_signals(query_text)
