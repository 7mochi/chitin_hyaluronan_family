from __future__ import annotations

import atexit

from app import logger
from app import session
from app.common.pandas_utils import print_df
from app.steps.missing_sequences import step_four
from app.steps.ncbi import step_two
from app.steps.parse_hmmsearch import step_one
from app.steps.pre_tree import step_three

logger.configure_logging(
    log_level=session.settings.APP_LOG_LEVEL,
)
logger.overwrite_exception_hook()
atexit.register(logger.restore_exception_hook)


def main() -> None:
    df = step_one()
    df = step_two(df)
    df = step_three(df)
    df, df_missing = step_four(df)

    print_df(df)
    print_df(df_missing)

    df = df.head(20)
    df_missing = df_missing.head(20)

    print_df(df)
    print_df(df_missing)


if __name__ == "__main__":
    main()
