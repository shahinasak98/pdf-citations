import os
import uuid
from pathlib import Path


def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def new_id(prefix: str = "") -> str:
    u = uuid.uuid4().hex
    return f"{prefix}{u}" if prefix else u


def safe_filename(name: str) -> str:
    # very basic
    return "".join(c for c in name if c.isalnum() or c in (" ", ".", "_", "-")).strip().replace(" ", "_")


def read_text_snippet(text: str, max_len: int = 300) -> str:
    t = " ".join(text.split())
    return t[:max_len] + ("..." if len(t) > max_len else "")