"""Central logging configuration for MIKA."""

from __future__ import annotations

import logging
from pathlib import Path


def configure_logging(
    level: str = "INFO",
    log_dir: str | Path = "logs",
) -> logging.Logger:
    """Configure console and UTF-8 file logging, avoiding duplicate handlers."""
    logger = logging.getLogger("mika")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False

    if logger.handlers:
        return logger

    directory = Path(log_dir)
    directory.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    file_handler = logging.FileHandler(directory / "mika.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger
