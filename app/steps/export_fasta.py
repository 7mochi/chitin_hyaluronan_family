from __future__ import annotations

from pathlib import Path

import fastaparser
import pandas as pd
from pandas import DataFrame

_CACHE_PATH = Path(".outputs/filtered_sequences.fasta")


def export_sequences_fasta(
    df: DataFrame | None = None,
    output_path: str | None = None,
) -> DataFrame:
    cache_path = Path(output_path) if output_path else _CACHE_PATH

    if df is None or len(df) == 0:
        from app.steps.missing_sequences import split_missing_sequences

        df, _ = split_missing_sequences()

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, "w") as fh:
        writer = fastaparser.Writer(fh)
        writer.writefastas(
            [(str(row["kegg"]), str(row["sequence"])) for _, row in df.iterrows()],
        )

    return df


if __name__ == "__main__":
    import sys

    input_file = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    df = pd.read_parquet(input_file) if input_file else None
    df = export_sequences_fasta(df, output_path=output_file)
    print(f"Exported FASTA with {len(df)} records")
    print(f"Output: {output_file or _CACHE_PATH}")
