import hashlib
import os
from database.config import PBKDF2_ALGORITHM, PBKDF2_ITERATIONS, SALT_BYTES

def hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    if salt is None:
        salt = os.urandom(SALT_BYTES)
    pwd_hash = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
    )
    return pwd_hash.hex(), salt.hex()