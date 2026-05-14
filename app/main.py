from __future__ import annotations

import atexit

from app import logger
from app import session
from app.common.pandas_utils import print_df
from app.steps.export_fasta import export_sequences_fasta
from app.steps.missing_sequences import split_missing_sequences
from app.steps.ncbi import extract_target_sequences
from app.steps.parse_hmmsearch import load_filtered_hmmsearch_hits
from app.steps.pre_tree import build_kegg_fasta

logger.configure_logging(
    log_level=session.settings.APP_LOG_LEVEL,
)
logger.overwrite_exception_hook()
atexit.register(logger.restore_exception_hook)


def main() -> None:
    df = load_filtered_hmmsearch_hits()
    df = extract_target_sequences(df)
    df = build_kegg_fasta(df)
    df, df_missing = split_missing_sequences(df)
    df = export_sequences_fasta(df)

    print_df(df)
    print_df(df_missing)

    df = df.head(20)
    df_missing = df_missing.head(20)

    print_df(df)
    print_df(df_missing)


if __name__ == "__main__":
    main()
