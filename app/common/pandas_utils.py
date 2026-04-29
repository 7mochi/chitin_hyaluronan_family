from __future__ import annotations

import pandas as pd


def print_df(df: pd.DataFrame) -> None:
    pd.set_option("display.max_rows", len(df))
    print(df)
    pd.reset_option("display.max_rows")
