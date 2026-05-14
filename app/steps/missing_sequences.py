from __future__ import annotations

from pathlib import Path

import pandas as pd
from pandas import DataFrame

_CACHE_PATH = Path(".outputs/missing_sequences.parquet")


def split_missing_sequences(df: DataFrame) -> tuple[DataFrame, DataFrame]:
    if _CACHE_PATH.exists():
        df_missing = pd.read_parquet(_CACHE_PATH)
        df_filtered = df.dropna(subset=["sequence"]).copy()
        return df_filtered, df_missing

    df_missing = df[df["sequence"].isna()].copy()
    df_filtered = df.dropna(subset=["sequence"]).copy()

    _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_missing.to_parquet(_CACHE_PATH, index=False)
    return df_filtered, df_missing
