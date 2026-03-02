from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any
import pandas as pd

REQUIRED_COLUMNS = [
    "url","name","description","duration","remote_support","adaptive_support","test_type"
]

def normalize_yes_no(val: Any) -> str:
    s = str(val).strip().lower()
    if s in {"yes","y","true","1"}:
        return "Yes"
    return "No"

def normalize_test_type(val: Any) -> List[str]:
    # Stored as semi-colon or comma separated string in CSV
    if val is None:
        return []
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    s = str(val)
    parts = [p.strip() for p in s.replace("|", ",").replace(";", ",").split(",")]
    return [p for p in parts if p]

@dataclass
class Catalogue:
    df: pd.DataFrame

    @classmethod
    def load_csv(cls, path: str) -> "Catalogue":
        df = pd.read_csv(path)
        missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing:
            raise ValueError(f"Catalogue missing columns: {missing}")

        df = df.copy()
        df["duration"] = pd.to_numeric(df["duration"], errors="coerce").fillna(0).astype(int)
        df["remote_support"] = df["remote_support"].map(normalize_yes_no)
        df["adaptive_support"] = df["adaptive_support"].map(normalize_yes_no)
        # Keep original string for vectorization too
        df["test_type"] = df["test_type"].apply(lambda x: ", ".join(normalize_test_type(x)))
        return cls(df=df)

    def to_records(self) -> List[Dict[str, Any]]:
        return self.df.to_dict(orient="records")
