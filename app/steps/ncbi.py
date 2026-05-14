from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd
from Bio import SeqIO
from pandas import DataFrame
from tqdm import tqdm

_CACHE_PATH = Path(".outputs/target_sequences.parquet")


def extract_target_sequences(
    df: DataFrame,
    mode: Literal["hmm", "ali", "env"] = "hmm",
) -> DataFrame:
    if _CACHE_PATH.exists():
        return pd.read_parquet(_CACHE_PATH)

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

    _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(_CACHE_PATH, index=False)
    return df
