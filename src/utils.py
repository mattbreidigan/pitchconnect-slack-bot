"""
Utility functions: logging setup, text helpers.
"""
import logging
import re
import time
from typing import Dict, Any, Optional

import colorlog

from .config import Config


def setup_logging() -> logging.Logger:
    handler = colorlog.StreamHandler()
    handler.setFormatter(
        colorlog.ColoredFormatter(
            "%(log_color)s%(levelname)-8s%(reset)s %(asctime)s - %(name)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            log_colors={
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
                "CRITICAL": "red,bg_white",
            },
        )
    )
    root = logging.getLogger()
    root.addHandler(handler)
    root.setLevel(getattr(logging, Config.LOG_LEVEL, logging.INFO))
    return root


def extract_text_from_event(event: Dict[str, Any]) -> str:
    """Strip bot mentions and tidy whitespace from a Slack event's text."""
    text = event.get("text", "")
    text = re.sub(r"<@[A-Z0-9]+>", "", text)
    return " ".join(text.split())


def truncate_text(text: str, max_length: int = 3000) -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def build_error_message(error: Exception) -> str:
    msg = str(error).lower()
    if "connection" in msg or "network" in msg:
        return "Having trouble reaching the platform API. Please try again."
    if "timeout" in msg:
        return "The request timed out. Please try again."
    if "rate" in msg and "limit" in msg:
        return "Rate limited. Please wait a moment and retry."
    return "Something went wrong. Please try again."


# Module-level singletons
logger = setup_logging()
