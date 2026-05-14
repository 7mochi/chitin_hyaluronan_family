from __future__ import annotations

import re
from pathlib import Path

import fastaparser
import pandas as pd
from pandas import DataFrame
from pandas import Series

_CACHE_PATH = Path(".outputs/kegg_sequences.fasta")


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


def build_kegg_fasta(
    df: DataFrame | None = None,
    output_path: str | None = None,
) -> DataFrame:
    cache_path = Path(output_path) if output_path else _CACHE_PATH

    if df is None or len(df) == 0:
        from app.steps.ncbi import extract_target_sequences

        df = extract_target_sequences()

    df = df.copy()
    df["kegg"] = df["description"].apply(_build_kegg_base)
    df["kegg"] = _deduplicate_kegg(df["kegg"])

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, "w") as fh:
        writer = fastaparser.Writer(fh)
        writer.writefastas(
            [
                (str(row["kegg"]), str(row["sequence"]))
                for _, row in df.iterrows()
                if row["sequence"]
            ],
        )

    return df


if __name__ == "__main__":
    import sys

    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    df = pd.read_parquet(input_file) if input_file else None
    df = build_kegg_fasta(df, output_path=output_file)
    print(f"Built FASTA with {len(df)} records")
    print(f"Output: {output_file or _CACHE_PATH}")
