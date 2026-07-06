"""Application logging configuration.

Provides :func:`get_logger` which returns a configured logger with three
handlers:

* **Console** — human-readable output to stdout.
* **File** — all records (rotating) written to ``logs/app.log``.
* **Error** — ``ERROR`` and above (rotating) written to ``logs/error.log``.

Handlers are attached once per logger name so repeated calls are cheap and
do not duplicate log lines.
"""

from __future__ import annotations

import logging
import os
import sys
from logging.handlers import RotatingFileHandler

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
_MAX_BYTES = 5 * 1024 * 1024  # 5 MB per file
_BACKUP_COUNT = 5


def _resolve_level(level: str | int | None) -> int:
    if isinstance(level, int):
        return level
    if isinstance(level, str):
        return logging.getLevelName(level.upper())
    # Fall back to LOG_LEVEL env var, then INFO.
    env_level = os.getenv("LOG_LEVEL", "INFO").upper()
    resolved = logging.getLevelName(env_level)
    return resolved if isinstance(resolved, int) else logging.INFO


def get_logger(
    name: str = "multi_agent_ai", level: str | int | None = None
) -> logging.Logger:
    """Return a configured logger.

    Args:
        name: Logger name (typically ``__name__`` or the app name).
        level: Optional level override; falls back to the ``LOG_LEVEL``
            environment variable, then ``INFO``.
    """
    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers on repeated calls.
    if logger.handlers:
        return logger

    logger.setLevel(_resolve_level(level))
    logger.propagate = False

    formatter = logging.Formatter(fmt=_LOG_FORMAT, datefmt=_DATE_FORMAT)

    log_dir = os.getenv("LOG_DIR", "logs")
    os.makedirs(log_dir, exist_ok=True)

    # Console handler.
    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler — everything.
    file_handler = RotatingFileHandler(
        os.path.join(log_dir, "app.log"),
        maxBytes=_MAX_BYTES,
        backupCount=_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Error handler — ERROR and above only.
    error_handler = RotatingFileHandler(
        os.path.join(log_dir, "error.log"),
        maxBytes=_MAX_BYTES,
        backupCount=_BACKUP_COUNT,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    logger.addHandler(error_handler)

    return logger
