import os
import sys
from pathlib import Path


def resource_path(relative_path: str) -> Path:
    if hasattr(sys, "_MEIPASS"):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent.parent
    return base_path / relative_path


def user_data_dir() -> Path:
    path = Path.home() / "Library" / "Application Support" / "PotniStroski"
    path.mkdir(parents=True, exist_ok=True)
    return path