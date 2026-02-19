"""Logging configuration for the trading bot."""

import logging
import sys
from pathlib import Path
from datetime import datetime


_logger_configured = False


def setup_logging(
    log_dir: str = "logs",
    log_level: int = logging.INFO,
    console_level: int = logging.INFO,
) -> logging.Logger:
    """Configure logging for the application.

    Args:
        log_dir: Directory for log files.
        log_level: Logging level for file handler.
        console_level: Logging level for console handler.

    Returns:
        Configured root logger.
    """
    global _logger_configured
    logger = logging.getLogger("trading_bot")
    if _logger_configured:
        return logger
    _logger_configured = True

    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d")
    log_file = log_path / f"trading_bot_{timestamp}.log"

    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    # File handler - detailed logs
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(log_level)
    file_format = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_format)
    logger.addHandler(file_handler)

    # Console handler - user-friendly output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_format = logging.Formatter("%(message)s")
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    return logger
