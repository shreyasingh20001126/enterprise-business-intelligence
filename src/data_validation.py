"""Reusable validation helpers for tabular source data."""
from __future__ import annotations
import pandas as pd

def profile_dataframe(df: pd.DataFrame) -> dict:
    """Return a compact, reproducible quality profile for a dataframe."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame")
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_by_column": df.isna().sum().astype(int).to_dict(),
        "dtypes": df.dtypes.astype(str).to_dict(),
    }

def require_columns(df: pd.DataFrame, required: set[str]) -> None:
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
