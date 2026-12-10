"""Конфигурация базы данных."""

import os

# Путь к файлу БД. 
DB_PATH = os.getenv("CINESYNC_DB_PATH", "cinesync.db")