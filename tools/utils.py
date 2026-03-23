"""
Shared utilities for WAT framework tools.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")


def get_env(key: str, required: bool = True) -> str:
    """Get an environment variable, optionally raising if missing."""
    value = os.getenv(key)
    if required and not value:
        raise EnvironmentError(f"Missing required environment variable: {key}")
    return value


def tmp_path(filename: str) -> Path:
    """Return a path inside .tmp/, creating the directory if needed."""
    tmp = Path(__file__).parent.parent / ".tmp"
    tmp.mkdir(exist_ok=True)
    return tmp / filename
