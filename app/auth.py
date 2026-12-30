"""Optional environment-configured authentication for ReviewAssist."""

import hashlib
import hmac
import os
import sqlite3
from pathlib import Path
from secrets import token_hex


SCRYPT_N = 16384
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32
USERS_DB = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "reviewassist_users.db"
)


def _connect_users_db() -> sqlite3.Connection:
    USERS_DB.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(USERS_DB)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    return connection


def register_user(email: str, password: str) -> tuple[bool, str]:
    """Register a new user in the local SQLite auth database."""

    normalized_email = email.strip().lower()

    if "@" not in normalized_email or "." not in normalized_email:
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    connection = _connect_users_db()
    try:
        connection.execute(
            """
            INSERT INTO users (email, password_hash, created_at)
            VALUES (?, ?, datetime('now'))
            """,
            (normalized_email, hash_password(password)),
        )
        connection.commit()
        return True, normalized_email
    except sqlite3.IntegrityError:
        return False, "An account already exists for this email."
    finally:
        connection.close()


def authenticate_registered_user(email: str, password: str) -> bool:
    """Authenticate a locally registered user."""

    connection = _connect_users_db()
    try:
        row = connection.execute(
            "SELECT password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return False
    return verify_password(password, row[0])


def hash_password(password: str) -> str:
    """Create an scrypt password hash in storage-safe form."""

    salt = token_hex(16)
    derived_key = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt.encode("utf-8"),
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    return (
        f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}"
        f"${salt}${derived_key.hex()}"
    )


def verify_password(password: str, encoded_hash: str) -> bool:
    """Verify a password against an scrypt encoded hash."""

    try:
        algorithm, n, r, p, salt, expected_hex = encoded_hash.split("$", 5)
        if algorithm != "scrypt":
            return False

        expected = bytes.fromhex(expected_hex)
        derived_key = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt.encode("utf-8"),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(expected),
        )
        return hmac.compare_digest(derived_key, expected)
    except (ValueError, TypeError):
        return False


def authenticate(email: str, password: str) -> bool:
    """Authenticate against environment-configured demo credentials."""

    configured_email = os.getenv("REVIEWASSIST_AUTH_EMAIL", "").strip()
    configured_hash = os.getenv(
        "REVIEWASSIST_AUTH_PASSWORD_HASH",
        "",
    ).strip()

    if configured_email and configured_hash:
        email_matches = hmac.compare_digest(
            email.strip().lower(),
            configured_email.lower(),
        )
        if email_matches and verify_password(password, configured_hash):
            return True

    return authenticate_registered_user(email, password)


def authentication_configured() -> bool:
    """Return whether both required authentication environment values exist."""

    return bool(
        os.getenv("REVIEWASSIST_AUTH_EMAIL", "").strip()
        and os.getenv(
            "REVIEWASSIST_AUTH_PASSWORD_HASH",
            "",
        ).strip()
    )
