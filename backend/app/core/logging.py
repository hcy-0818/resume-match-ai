"""Logging setup.

Privacy rule: never log raw resume text or parsed resume content — only
metadata such as ids, file names and status transitions.
"""

import logging


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
