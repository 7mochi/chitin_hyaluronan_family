from __future__ import annotations

import atexit

from app import logger
from app import session
from app.common.pandas_utils import print_df
from app.steps.parse_hmmsearch import step_one

logger.configure_logging(
    log_level=session.settings.APP_LOG_LEVEL,
)
logger.overwrite_exception_hook()
atexit.register(logger.restore_exception_hook)


def main() -> None:
    df = step_one()
    df = df.head(10)

    print_df(df)


if __name__ == "__main__":
    main()
