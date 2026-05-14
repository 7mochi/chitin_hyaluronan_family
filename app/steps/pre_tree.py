from __future__ import annotations

import re
from pathlib import Path

import fastaparser
from pandas import DataFrame
from pandas import Series

_FASTA_PATH = Path(".outputs/step3_kegg_sequences.fasta")


def _build_kegg_base(description: str) -> str:
    desc_lower = description.lower()
    if "chitin" in desc_lower:
        prefix = "C"
    elif "hyaluronan" in desc_lower:
        prefix = "H"
    else:
        prefix = "N"

    match = re.search(r"\[([^\]]+)\]", description)
    if match:
        parts = match.group(1).split()
        genus_code = parts[0][0].lower() if len(parts) > 0 else ""
        species_code = parts[1][:2].lower() if len(parts) > 1 else ""
    else:
        genus_code = ""
        species_code = ""

    return f"{prefix}{genus_code}{species_code}"


def _deduplicate_kegg(series: Series) -> Series:
    counts: dict[str, int] = {}
    result = []
    for val in series:
        if val not in counts:
            counts[val] = 0
            result.append(val)
        else:
            counts[val] += 1
            result.append(f"{val}{counts[val]}")
    return Series(result, index=series.index)


def step_three(df: DataFrame) -> DataFrame:
    df = df.copy()
    df["kegg"] = df["description"].apply(_build_kegg_base)
    df["kegg"] = _deduplicate_kegg(df["kegg"])

    _FASTA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(_FASTA_PATH, "w") as fh:
        writer = fastaparser.Writer(fh)
        writer.writefastas(
            [
                (str(row["kegg"]), str(row["sequence"]))
                for _, row in df.iterrows()
                if row["sequence"]
            ],
        )

    return df
