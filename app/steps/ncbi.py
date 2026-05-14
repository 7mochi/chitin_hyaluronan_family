from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd
from Bio import SeqIO
from pandas import DataFrame
from tqdm import tqdm

_CACHE_PATH = Path(".outputs/target_sequences.parquet")


def extract_target_sequences(
    df: DataFrame | None = None,
    mode: Literal["hmm", "ali", "env"] = "hmm",
    output_path: str | None = None,
) -> DataFrame:
    cache_path = Path(output_path) if output_path else _CACHE_PATH
    if cache_path.exists():
        return pd.read_parquet(cache_path)

    if df is None or len(df) == 0:
        from app.steps.parse_hmmsearch import load_filtered_hmmsearch_hits

        df = load_filtered_hmmsearch_hits()

    from_col = f"{mode}_from"
    to_col = f"{mode}_to"

    coords: dict[str, tuple[int, int]] = {
        row["target_name"]: (int(row[from_col]), int(row[to_col]))
        for _, row in df.iterrows()
    }
    target_set = set(coords)
    remaining = len(target_set)
    seq_dict: dict[str, str] = {}

    with open(".inputs/ncbi/feb_combined.faa") as fh:
        for record in tqdm(
            SeqIO.parse(fh, "fasta"),
            desc="Scanning FASTA",
            unit=" seqs",
        ):
            if record.id in target_set:
                start, end = coords[record.id]
                seq_dict[record.id] = str(record.seq[start - 1 : end])
                remaining -= 1
                if remaining == 0:
                    break

    df = df.copy()
    df["sequence"] = df["target_name"].map(seq_dict)

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache_path, index=False)
    return df


if __name__ == "__main__":
    import sys

    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    df = pd.read_parquet(input_file) if input_file else None
    df = extract_target_sequences(df, output_path=output_file)
    print(f"Extracted sequences for {len(df)} records")
    print(f"Output: {output_file or _CACHE_PATH}")
    print(df.head())
