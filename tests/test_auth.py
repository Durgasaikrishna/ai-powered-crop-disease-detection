"""Tests for secure authentication, OTP login, password reset, and route protection."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.database import get_connection
from tests.conftest import make_test_image_bytes


def test_protected_routes_reject_unauthenticated_requests(
    unauthenticated_client: TestClient,
) -> None:
    assert unauthenticated_client.get("/api/auth/me").status_code == 401
    assert unauthenticated_client.get("/api/history").status_code == 401
    assert unauthenticated_client.get("/api/advisory").status_code == 401
    assert (
        unauthenticated_client.post(
            "/api/predict",
            files={"file": ("leaf.jpg", make_test_image_bytes(), "image/jpeg")},
        ).status_code
        == 401
    )


def test_register_hashes_password_and_logs_in_email_and_mobile_otp(
    unauthenticated_client: TestClient, test_settings
) -> None:
    reg = unauthenticated_client.post(
        "/api/auth/register",
        json={
            "full_name": "Ramesh Kumar",
            "email": "ramesh@gmail.com",
            "country_code": "+91",
            "mobile_number": "9123456789",
            "password": "MySecretPassword",
            "remember_me": True,
        },
    )
    assert reg.status_code == 201
    token = reg.json()["token"]
    assert reg.json()["user"]["email"] == "ramesh@gmail.com"

    # Ensure plaintext password is never stored in SQLite
    with get_connection(test_settings.db_path) as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE email = ?", ("ramesh@gmail.com",)
        ).fetchone()
        assert row is not None
        assert row["password_hash"].startswith("pbkdf2_sha256$")
        assert "MySecretPassword" not in row["password_hash"]

    # Duplicate email returns 409
    dup = unauthenticated_client.post(
        "/api/auth/register",
        json={
            "full_name": "Duplicate",
            "email": "ramesh@gmail.com",
            "password": "AnotherPassword1",
        },
    )
    assert dup.status_code == 409

    # Wrong email password returns 401
    bad_email = unauthenticated_client.post(
        "/api/auth/login/email",
        json={"email": "ramesh@gmail.com", "password": "WrongPassword"},
    )
    assert bad_email.status_code == 401

    # Valid email login returns fresh session
    good_email = unauthenticated_client.post(
        "/api/auth/login/email",
        json={"email": "ramesh@gmail.com", "password": "MySecretPassword"},
    )
    assert good_email.status_code == 200
    assert good_email.json()["user"]["full_name"] == "Ramesh Kumar"

    # Mobile login step 1: verify mobile + password -> issues OTP challenge
    mobile_start = unauthenticated_client.post(
        "/api/auth/login/mobile",
        json={
            "country_code": "+91",
            "mobile_number": "9123456789",
            "password": "MySecretPassword",
        },
    )
    assert mobile_start.status_code == 200
    challenge = mobile_start.json()
    assert challenge["otp_required"] is True
    otp_code = challenge["dev_otp_code"]
    assert len(otp_code) == 6

    # Invalid OTP returns 401
    bad_otp = unauthenticated_client.post(
        "/api/auth/otp/verify",
        json={"challenge_id": challenge["challenge_id"], "otp_code": "000000"},
    )
    assert bad_otp.status_code == 401

    # Valid OTP returns authenticated session
    good_otp = unauthenticated_client.post(
        "/api/auth/otp/verify",
        json={"challenge_id": challenge["challenge_id"], "otp_code": otp_code},
    )
    assert good_otp.status_code == 200
    otp_token = good_otp.json()["token"]

    # Logout invalidates session
    me_ok = unauthenticated_client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {otp_token}"}
    )
    assert me_ok.status_code == 200

    logout_res = unauthenticated_client.post(
        "/api/auth/logout", headers={"Authorization": f"Bearer {otp_token}"}
    )
    assert logout_res.status_code == 200

    me_revoked = unauthenticated_client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {otp_token}"}
    )
    assert me_revoked.status_code == 401

    # Forgot & Reset password flow
    forgot = unauthenticated_client.post(
        "/api/auth/forgot-password",
        json={"email": "ramesh@gmail.com"},
    )
    assert forgot.status_code == 200
    reset_challenge = forgot.json()

    reset = unauthenticated_client.post(
        "/api/auth/reset-password",
        json={
            "challenge_id": reset_challenge["challenge_id"],
            "otp_code": reset_challenge["dev_otp_code"],
            "new_password": "UpdatedPassword99",
        },
    )
    assert reset.status_code == 200

    # Original session token was invalidated on password reset
    assert (
        unauthenticated_client.get(
            "/api/auth/me", headers={"Authorization": f"Bearer {token}"}
        ).status_code
        == 401
    )

    # New password works
    new_login = unauthenticated_client.post(
        "/api/auth/login/email",
        json={"email": "ramesh@gmail.com", "password": "UpdatedPassword99"},
    )
    assert new_login.status_code == 200
