"""
Модуль безопасности: хэширование и проверка паролей.
Используется алгоритм PBKDF2-HMAC-SHA256 с солью.
Параметры (количество итераций, длина соли) берутся из database.config.
"""


from __future__ import annotations

import hashlib
import hmac
import os
from typing import Tuple

from database.config import PBKDF2_ALGORITHM, PBKDF2_ITERATIONS, SALT_BYTES


def generate_salt() -> bytes:
    """Генерирует криптостойкую случайную соль."""
    return os.urandom(SALT_BYTES)


def hash_password(password: str, salt: bytes | None = None) -> Tuple[str, str]:
    """
    Хэширует пароль.

    Returns:
        (password_hash_hex, salt_hex)
    """
    if salt is None:
        salt = generate_salt()

    pwd_hash = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return pwd_hash.hex(), salt.hex()


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    """
    Проверяет пароль против сохранённого хэша.

    Returns:
        True — пароль верный, False — нет.
    """
    try:
        salt_bytes = bytes.fromhex(salt)
        expected_hash = bytes.fromhex(password_hash)
    except ValueError:
        return False

    dk = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt_bytes,
        PBKDF2_ITERATIONS,
    )
    return hmac.compare_digest(dk, expected_hash)