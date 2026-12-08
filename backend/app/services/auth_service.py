"""Secure authentication, password hashing, OTP verification, and session service."""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import re
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from ..database import get_connection, init_db

logger = logging.getLogger(__name__)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
DIGITS_REGEX = re.compile(r"\D+")

PBKDF2_ITERATIONS = 260_000
OTP_TTL_MINUTES = 5
RESET_OTP_TTL_MINUTES = 10
SESSION_SHORT_HOURS = 12
SESSION_REMEMBER_DAYS = 30


class AuthError(Exception):
    """Domain error carrying HTTP status and structured error code."""

    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def hash_password(password: str) -> str:
    """Hash a plaintext password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return f"pbkdf2_sha256${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        algorithm, salt_hex, hash_hex = stored_hash.split("$", 2)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, TypeError):
        return False

    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return hmac.compare_digest(derived, expected)


def _hash_secret(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_email(email: Optional[str]) -> Optional[str]:
    if not email:
        return None
    cleaned = email.strip().lower()
    if not cleaned:
        return None
    if not EMAIL_REGEX.match(cleaned):
        raise AuthError(400, "INVALID_EMAIL", "Please enter a valid email address.")
    return cleaned


def normalize_phone(
    country_code: Optional[str], mobile_number: Optional[str]
) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Normalize country code and mobile number into E.164 format."""
    if not mobile_number or not mobile_number.strip():
        return None, None, None

    cc_digits = DIGITS_REGEX.sub("", (country_code or "+91").strip())
    num_digits = DIGITS_REGEX.sub("", mobile_number.strip())

    if not cc_digits or len(cc_digits) > 4:
        raise AuthError(400, "INVALID_COUNTRY_CODE", "Please select a valid country code.")
    if len(num_digits) < 6 or len(num_digits) > 15:
        raise AuthError(
            400,
            "INVALID_MOBILE_NUMBER",
            "Mobile number must be between 6 and 15 digits.",
        )

    cc_formatted = f"+{cc_digits}"
    return cc_formatted, num_digits, f"{cc_formatted}{num_digits}"


def _serialize_user(row: Any) -> Dict[str, Any]:
    return {
        "id": int(row["id"]),
        "full_name": row["full_name"],
        "email": row["email"],
        "country_code": row["country_code"],
        "mobile_number": row["mobile_number"],
        "phone_e164": row["phone_e164"],
        "created_at": row["created_at"],
    }


def _create_session(
    db_path: Path, user_id: int, remember_me: bool = False
) -> Tuple[str, str]:
    """Create a persistent session token in SQLite and return (raw_token, expires_at)."""
    raw_token = secrets.token_urlsafe(36)
    token_hash = _hash_secret(raw_token)
    now = datetime.now(timezone.utc)
    delta = (
        timedelta(days=SESSION_REMEMBER_DAYS)
        if remember_me
        else timedelta(hours=SESSION_SHORT_HOURS)
    )
    expires_at = (now + delta).isoformat()

    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO sessions (user_id, token_hash, remember_me, expires_at, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, token_hash, 1 if remember_me else 0, expires_at, now.isoformat()),
        )
    return raw_token, expires_at


def _issue_otp(
    db_path: Path, user_id: int, purpose: str, ttl_minutes: int
) -> Dict[str, Any]:
    """Generate and store a hashed 6-digit OTP challenge in SQLite."""
    otp_code = f"{secrets.randbelow(900000) + 100000}"
    challenge_id = secrets.token_urlsafe(24)
    now = datetime.now(timezone.utc)
    expires_at = (now + timedelta(minutes=ttl_minutes)).isoformat()

    with get_connection(db_path) as conn:
        # Invalidate previous unconsumed OTPs for the same user + purpose
        conn.execute(
            "UPDATE otp_codes SET consumed = 1 WHERE user_id = ? AND purpose = ? AND consumed = 0",
            (user_id, purpose),
        )
        conn.execute(
            """
            INSERT INTO otp_codes (challenge_id, user_id, purpose, code_hash, expires_at, consumed, created_at)
            VALUES (?, ?, ?, ?, ?, 0, ?)
            """,
            (
                challenge_id,
                user_id,
                purpose,
                _hash_secret(f"{challenge_id}:{otp_code}"),
                expires_at,
                now.isoformat(),
            ),
        )

    logger.info("Issued %s OTP challenge %s for user_id=%s", purpose, challenge_id, user_id)

    expose_dev_otp = os.getenv("APP_ENV", "development").lower() in ("development", "dev", "test")
    payload: Dict[str, Any] = {
        "challenge_id": challenge_id,
        "expires_in_seconds": ttl_minutes * 60,
    }
    if expose_dev_otp and not os.getenv("SMS_PROVIDER_API_KEY"):
        # Local development fallback so testers can complete real OTP verification without an external SMS gateway
        payload["dev_otp_code"] = otp_code
    return payload


def _verify_otp_challenge(
    db_path: Path, challenge_id: str, otp_code: str, expected_purpose: str
) -> int:
    """Verify an unconsumed, unexpired OTP code and return the owning user_id."""
    init_db(db_path)
    cleaned_code = otp_code.strip()
    if not cleaned_code.isdigit() or len(cleaned_code) != 6:
        raise AuthError(400, "INVALID_OTP", "Please enter a valid 6-digit verification code.")

    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT id, user_id, purpose, code_hash, expires_at, consumed
            FROM otp_codes
            WHERE challenge_id = ?
            """,
            (challenge_id,),
        ).fetchone()

        if row is None or row["purpose"] != expected_purpose:
            raise AuthError(400, "OTP_INVALID", "Invalid verification challenge. Please request a new code.")
        if int(row["consumed"]) == 1:
            raise AuthError(400, "OTP_USED", "This verification code has already been used.")

        expires_dt = datetime.fromisoformat(row["expires_at"])
        if datetime.now(timezone.utc) > expires_dt:
            raise AuthError(400, "OTP_EXPIRED", "Verification code has expired. Please request a new code.")

        candidate_hash = _hash_secret(f"{challenge_id}:{cleaned_code}")
        if not hmac.compare_digest(candidate_hash, row["code_hash"]):
            raise AuthError(401, "OTP_MISMATCH", "Incorrect verification code. Please try again.")

        conn.execute("UPDATE otp_codes SET consumed = 1 WHERE id = ?", (row["id"],))
        return int(row["user_id"])


def register_user(
    db_path: Path,
    *,
    full_name: str,
    email: Optional[str],
    country_code: Optional[str],
    mobile_number: Optional[str],
    password: str,
    remember_me: bool = False,
) -> Dict[str, Any]:
    """Register a new user with email and/or mobile number and issue an active session."""
    init_db(db_path)
    clean_name = full_name.strip()
    if len(clean_name) < 2:
        raise AuthError(400, "INVALID_NAME", "Please enter your full name (at least 2 characters).")

    if len(password) < 6:
        raise AuthError(400, "WEAK_PASSWORD", "Password must be at least 6 characters long.")

    clean_email = normalize_email(email)
    cc_fmt, mob_digits, phone_e164 = normalize_phone(country_code, mobile_number)

    if not clean_email and not phone_e164:
        raise AuthError(
            400,
            "MISSING_CONTACT",
            "Please provide an email address or a mobile number to create an account.",
        )

    pw_hash = hash_password(password)
    now = datetime.now(timezone.utc).isoformat()

    with get_connection(db_path) as conn:
        if clean_email:
            existing_email = conn.execute(
                "SELECT id FROM users WHERE email = ?", (clean_email,)
            ).fetchone()
            if existing_email:
                raise AuthError(409, "EMAIL_EXISTS", "An account with this email already exists.")

        if phone_e164:
            existing_phone = conn.execute(
                "SELECT id FROM users WHERE phone_e164 = ?", (phone_e164,)
            ).fetchone()
            if existing_phone:
                raise AuthError(409, "MOBILE_EXISTS", "An account with this mobile number already exists.")

        cursor = conn.execute(
            """
            INSERT INTO users (full_name, email, country_code, mobile_number, phone_e164, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (clean_name, clean_email, cc_fmt, mob_digits, phone_e164, pw_hash, now),
        )
        user_id = int(cursor.lastrowid)
        user_row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    token, expires_at = _create_session(db_path, user_id, remember_me=remember_me)
    return {
        "token": token,
        "expires_at": expires_at,
        "user": _serialize_user(user_row),
    }


def login_with_email(
    db_path: Path, *, email: str, password: str, remember_me: bool = False
) -> Dict[str, Any]:
    """Authenticate a user using email and password."""
    init_db(db_path)
    clean_email = normalize_email(email)
    if not clean_email or not password:
        raise AuthError(400, "MISSING_CREDENTIALS", "Email and password are required.")

    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?", (clean_email,)
        ).fetchone()

    if row is None or not verify_password(password, row["password_hash"]):
        raise AuthError(401, "INVALID_CREDENTIALS", "Invalid email or password.")

    token, expires_at = _create_session(db_path, int(row["id"]), remember_me=remember_me)
    return {
        "token": token,
        "expires_at": expires_at,
        "user": _serialize_user(row),
    }


def start_mobile_login(
    db_path: Path, *, country_code: str, mobile_number: str, password: str
) -> Dict[str, Any]:
    """Verify mobile number + password and issue an OTP challenge for step-2 verification."""
    init_db(db_path)
    _, _, phone_e164 = normalize_phone(country_code, mobile_number)
    if not phone_e164 or not password:
        raise AuthError(400, "MISSING_CREDENTIALS", "Mobile number and password are required.")

    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE phone_e164 = ?", (phone_e164,)
        ).fetchone()

    if row is None or not verify_password(password, row["password_hash"]):
        raise AuthError(401, "INVALID_CREDENTIALS", "Invalid mobile number or password.")

    otp_info = _issue_otp(db_path, int(row["id"]), purpose="mobile_login", ttl_minutes=OTP_TTL_MINUTES)
    return {
        "otp_required": True,
        "phone_e164": phone_e164,
        **otp_info,
    }


def request_mobile_otp(
    db_path: Path, *, country_code: str, mobile_number: str
) -> Dict[str, Any]:
    """Issue/resend an OTP challenge for an existing mobile user."""
    init_db(db_path)
    _, _, phone_e164 = normalize_phone(country_code, mobile_number)
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT id FROM users WHERE phone_e164 = ?", (phone_e164,)
        ).fetchone()
    if row is None:
        raise AuthError(404, "USER_NOT_FOUND", "No account found for this mobile number.")

    otp_info = _issue_otp(db_path, int(row["id"]), purpose="mobile_login", ttl_minutes=OTP_TTL_MINUTES)
    return {"otp_required": True, "phone_e164": phone_e164, **otp_info}


def verify_mobile_otp_and_login(
    db_path: Path, *, challenge_id: str, otp_code: str, remember_me: bool = False
) -> Dict[str, Any]:
    """Verify mobile login OTP and create an authenticated user session."""
    user_id = _verify_otp_challenge(
        db_path, challenge_id=challenge_id, otp_code=otp_code, expected_purpose="mobile_login"
    )
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise AuthError(404, "USER_NOT_FOUND", "Account no longer exists.")

    token, expires_at = _create_session(db_path, user_id, remember_me=remember_me)
    return {
        "token": token,
        "expires_at": expires_at,
        "user": _serialize_user(row),
    }


def request_password_reset(
    db_path: Path,
    *,
    email: Optional[str] = None,
    country_code: Optional[str] = None,
    mobile_number: Optional[str] = None,
) -> Dict[str, Any]:
    """Issue a password reset OTP challenge for a registered email or mobile user."""
    init_db(db_path)
    clean_email = normalize_email(email) if email else None
    _, _, phone_e164 = (
        normalize_phone(country_code, mobile_number)
        if mobile_number
        else (None, None, None)
    )

    if not clean_email and not phone_e164:
        raise AuthError(400, "MISSING_CONTACT", "Please enter your registered email or mobile number.")

    with get_connection(db_path) as conn:
        if clean_email:
            row = conn.execute("SELECT id FROM users WHERE email = ?", (clean_email,)).fetchone()
        else:
            row = conn.execute("SELECT id FROM users WHERE phone_e164 = ?", (phone_e164,)).fetchone()

    if row is None:
        raise AuthError(404, "USER_NOT_FOUND", "No registered account matched those details.")

    otp_info = _issue_otp(
        db_path, int(row["id"]), purpose="password_reset", ttl_minutes=RESET_OTP_TTL_MINUTES
    )
    return {
        "message": "Verification code generated. Enter the 6-digit code and your new password.",
        **otp_info,
    }


def reset_password_with_otp(
    db_path: Path, *, challenge_id: str, otp_code: str, new_password: str
) -> Dict[str, str]:
    """Verify reset OTP, update password hash, and revoke existing sessions."""
    if len(new_password) < 6:
        raise AuthError(400, "WEAK_PASSWORD", "New password must be at least 6 characters long.")

    user_id = _verify_otp_challenge(
        db_path, challenge_id=challenge_id, otp_code=otp_code, expected_purpose="password_reset"
    )
    new_hash = hash_password(new_password)
    with get_connection(db_path) as conn:
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user_id))
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
    return {"message": "Password has been reset successfully. Please sign in with your new password."}


def get_user_by_token(db_path: Path, raw_token: str) -> Optional[Dict[str, Any]]:
    """Validate a Bearer session token and return the associated user if active."""
    if not raw_token:
        return None
    init_db(db_path)
    token_hash = _hash_secret(raw_token)
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT s.id AS session_id, s.expires_at, u.*
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ?
            """,
            (token_hash,),
        ).fetchone()
        if row is None:
            return None

        expires_dt = datetime.fromisoformat(row["expires_at"])
        if datetime.now(timezone.utc) > expires_dt:
            conn.execute("DELETE FROM sessions WHERE id = ?", (row["session_id"],))
            return None

    return _serialize_user(row)


def revoke_session(db_path: Path, raw_token: str) -> None:
    """Delete a session token from SQLite on logout."""
    if not raw_token:
        return
    init_db(db_path)
    token_hash = _hash_secret(raw_token)
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
