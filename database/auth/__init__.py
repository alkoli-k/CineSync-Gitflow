#Пакет аутентификации.

from .users import register_user, authenticate_user

__all__ = ["register_user", "authenticate_user"]
"""Файл __init__.py превращает папку auth/ в пакет Python.

Реэкспортирует register_user и authenticate_user, чтобы их можно было
импортировать напрямую из auth, не указывая внутренний файл .users.

Список __all__ определяет, какие имена считаются публичным API этого пакета."""