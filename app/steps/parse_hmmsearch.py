from __future__ import annotations

from pathlib import Path

import pandas as pd
from pandas import DataFrame
from tqdm import tqdm

COLUMNS = [
    "target_name",
    "target_accession",
    "tlen",
    "query_name",
    "query_accession",
    "qlen",
    "evalue",
    "score",
    "bias",
    "dom_num",
    "dom_of",
    "dom_c_evalue",
    "dom_i_evalue",
    "dom_score",
    "dom_bias",
    "hmm_from",
    "hmm_to",
    "ali_from",
    "ali_to",
    "env_from",
    "env_to",
    "acc",
    "description",
]

_CACHE_PATH = Path(".outputs/filtered_hmmsearch_hits.parquet")


def _load_hmmsearch() -> DataFrame:
    rows = []
    with open(".inputs/hmmsearch/metazoa_domt_gen.tab") as file:
        for line in tqdm(file, desc="Reading hmmsearch database", unit=" lines"):
            if line.startswith("#"):
                continue
            rows.append(line.strip().split(maxsplit=22))

    df = DataFrame(rows, columns=COLUMNS)
    df["evalue"] = df["evalue"].astype(float)
    df = df[df["evalue"] <= 0.0001]
    df = df.drop_duplicates(subset="target_name", keep="first")
    return df


def _load_gtf_ids() -> set[str]:
    df = pd.read_csv(
        ".inputs/gtf/gtf_cgchscf.tab",
        sep="\t",
        header=None,
        usecols=[2, 3],
        dtype={2: str, 3: str},
    )
    df = df.drop_duplicates(subset=2, keep="first")
    return set(df[3])


def load_filtered_hmmsearch_hits() -> DataFrame:
    if _CACHE_PATH.exists():
        return pd.read_parquet(_CACHE_PATH)

    df_hmm = _load_hmmsearch()
    gtf_ids = _load_gtf_ids()
    df_filtered = df_hmm[df_hmm["target_name"].isin(gtf_ids)]

    _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_filtered.to_parquet(_CACHE_PATH, index=False)
    return df_filtered
