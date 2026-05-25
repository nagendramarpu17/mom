"""Environment configuration — loads .env from project or executable directory."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def load_environment() -> Path | None:
    """Load .env and return the path used, or None if no file was found."""
    candidates: list[Path] = []
    if getattr(sys, "frozen", False):
        candidates.append(Path(sys.executable).resolve().parent / ".env")
    candidates.append(project_root() / ".env")
    candidates.append(Path.cwd() / ".env")

    for env_path in candidates:
        if env_path.is_file():
            load_dotenv(env_path, override=True)
            return env_path.resolve()

    load_dotenv()
    return None


def get_openai_api_key() -> str:
    load_environment()
    key = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not key:
        raise ValueError(
            "OPENAI_API_KEY is not set. Add it to .env in the project folder "
            f"({project_root() / '.env'}) and restart the application."
        )
    return key
