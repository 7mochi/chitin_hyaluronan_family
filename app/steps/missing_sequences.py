from __future__ import annotations

from pathlib import Path

import pandas as pd
from pandas import DataFrame

_CACHE_PATH_FILTERED = Path(".outputs/filtered_sequences.parquet")
_CACHE_PATH_MISSING = Path(".outputs/missing_sequences.parquet")


def _split_sequences(df: DataFrame) -> tuple[DataFrame, DataFrame]:
    df = df.copy()
    sequence = df["sequence"].astype("string").str.strip()
    is_missing = sequence.isna() | (sequence == "")

    df_missing = df[is_missing].copy()
    df_filtered = df[~is_missing].copy()
    df_filtered["sequence"] = sequence[~is_missing].to_numpy()
    return df_filtered, df_missing


def split_missing_sequences(
    df: DataFrame | None = None,
    output_path: str | None = None,
) -> tuple[DataFrame, DataFrame]:
    if output_path:
        output_base = Path(output_path)
        cache_path_filtered = (
            output_base.parent / f"{output_base.stem}_filtered.parquet"
        )
        cache_path_missing = output_base.parent / f"{output_base.stem}_missing.parquet"
    else:
        cache_path_filtered = _CACHE_PATH_FILTERED
        cache_path_missing = _CACHE_PATH_MISSING

    if cache_path_filtered.exists() and cache_path_missing.exists():
        df_filtered = pd.read_parquet(cache_path_filtered)
        df_missing = pd.read_parquet(cache_path_missing)
        if "sequence" in df_filtered:
            df_filtered["sequence"] = (
                df_filtered["sequence"].astype("string").str.strip()
            )
            df_filtered = df_filtered[
                df_filtered["sequence"].notna() & (df_filtered["sequence"] != "")
            ].copy()
        return df_filtered, df_missing

    if df is None or len(df) == 0:
        from app.steps.pre_tree import build_kegg_fasta

        df = build_kegg_fasta()

    df_filtered, df_missing = _split_sequences(df)

    cache_path_filtered.parent.mkdir(parents=True, exist_ok=True)
    cache_path_missing.parent.mkdir(parents=True, exist_ok=True)
    df_filtered.to_parquet(cache_path_filtered, index=False)
    df_missing.to_parquet(cache_path_missing, index=False)
    return df_filtered, df_missing


if __name__ == "__main__":
    import sys

    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    df = pd.read_parquet(input_file) if input_file else None
    df_filtered, df_missing = split_missing_sequences(df, output_path=output_file)
    print(f"Valid sequences: {len(df_filtered)}")
    print(f"Missing sequences: {len(df_missing)}")
    if output_file:
        output_base = Path(output_file)
        print(
            f"Output (filtered): {output_base.parent / f'{output_base.stem}_filtered.parquet'}",
        )
        print(
            f"Output (missing): {output_base.parent / f'{output_base.stem}_missing.parquet'}",
        )
    else:
        print(f"Output (filtered): {_CACHE_PATH_FILTERED}")
        print(f"Output (missing): {_CACHE_PATH_MISSING}")
