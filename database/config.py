"""Конфигурация базы данных."""

import os
from pathlib import Path

DB_PATH = os.getenv(
    "CINESYNC_DB_PATH", str(Path(__file__).resolve().parents[1] / "cinesync.db")
)
