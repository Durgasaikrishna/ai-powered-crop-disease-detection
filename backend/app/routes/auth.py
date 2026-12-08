"""Authentication routes: registration, email/mobile login, OTP verification, password reset, logout."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from ..dependencies import extract_bearer_token, get_current_user
from ..schemas import (
    AuthSessionResponse,
    EmailLoginRequest,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    MobileLoginStartRequest,
    MobileOtpChallengeResponse,
    MobileOtpRequest,
    MobileOtpVerifyRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserPublic,
)
from ..services.auth_service import (
    AuthError,
    login_with_email,
    register_user,
    request_mobile_otp,
    request_password_reset,
    reset_password_with_otp,
    revoke_session,
    start_mobile_login,
    verify_mobile_otp_and_login,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _raise_auth_http(exc: AuthError) -> None:
    raise HTTPException(
        status_code=exc.status_code,
        detail={"code": exc.code, "message": exc.message},
    ) from exc


@router.post("/register", response_model=AuthSessionResponse, status_code=201)
def register(payload: RegisterRequest, request: Request) -> AuthSessionResponse:
    """Create a new user account and immediately return an active session."""
    settings = request.app.state.settings
    try:
        data = register_user(
            settings.db_path,
            full_name=payload.full_name,
            email=payload.email,
            country_code=payload.country_code,
            mobile_number=payload.mobile_number,
            password=payload.password,
            remember_me=payload.remember_me,
        )
        return AuthSessionResponse(**data)
    except AuthError as exc:
        _raise_auth_http(exc)


@router.post("/login/email", response_model=AuthSessionResponse)
def login_email(payload: EmailLoginRequest, request: Request) -> AuthSessionResponse:
    """Authenticate an existing user with email/Gmail and password."""
    settings = request.app.state.settings
    try:
        data = login_with_email(
            settings.db_path,
            email=payload.email,
            password=payload.password,
            remember_me=payload.remember_me,
        )
        return AuthSessionResponse(**data)
    except AuthError as exc:
        _raise_auth_http(exc)


@router.post("/login/mobile", response_model=MobileOtpChallengeResponse)
def login_mobile(
    payload: MobileLoginStartRequest, request: Request
) -> MobileOtpChallengeResponse:
    """Verify mobile number + password and issue an OTP challenge for step-2 login."""
    settings = request.app.state.settings
    try:
        data = start_mobile_login(
            settings.db_path,
            country_code=payload.country_code,
            mobile_number=payload.mobile_number,
            password=payload.password,
        )
        return MobileOtpChallengeResponse(**data)
    except AuthError as exc:
        _raise_auth_http(exc)


@router.post("/otp/request", response_model=MobileOtpChallengeResponse)
def resend_mobile_otp(
    payload: MobileOtpRequest, request: Request
) -> MobileOtpChallengeResponse:
    """Request or resend a 6-digit OTP code for a registered mobile number."""
    settings = request.app.state.settings
    try:
        data = request_mobile_otp(
            settings.db_path,
            country_code=payload.country_code,
            mobile_number=payload.mobile_number,
        )
        return MobileOtpChallengeResponse(**data)
    except AuthError as exc:
        _raise_auth_http(exc)


@router.post("/otp/verify", response_model=AuthSessionResponse)
def verify_otp(payload: MobileOtpVerifyRequest, request: Request) -> AuthSessionResponse:
    """Verify a 6-digit OTP challenge and return an authenticated session token."""
    settings = request.app.state.settings
    try:
        data = verify_mobile_otp_and_login(
            settings.db_path,
            challenge_id=payload.challenge_id,
            otp_code=payload.otp_code,
            remember_me=payload.remember_me,
        )
        return AuthSessionResponse(**data)
    except AuthError as exc:
        _raise_auth_http(exc)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(
    payload: ForgotPasswordRequest, request: Request
) -> ForgotPasswordResponse:
    """Request a 6-digit password reset code via registered email or mobile number."""
    settings = request.app.state.settings
    try:
        data = request_password_reset(
            settings.db_path,
            email=payload.email,
            country_code=payload.country_code,
            mobile_number=payload.mobile_number,
        )
        return ForgotPasswordResponse(**data)
    except AuthError as exc:
        _raise_auth_http(exc)


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, request: Request) -> dict:
    """Reset password using the 6-digit verification code."""
    settings = request.app.state.settings
    try:
        return reset_password_with_otp(
            settings.db_path,
            challenge_id=payload.challenge_id,
            otp_code=payload.otp_code,
            new_password=payload.new_password,
        )
    except AuthError as exc:
        _raise_auth_http(exc)


@router.get("/me", response_model=UserPublic)
def get_me(current_user: dict = Depends(get_current_user)) -> UserPublic:
    """Return the currently authenticated user profile."""
    return UserPublic(**current_user)


@router.post("/logout")
def logout(
    request: Request,
    authorization: str | None = Header(default=None),
) -> dict:
    """Revoke the active Bearer session token."""
    settings = request.app.state.settings
    if authorization:
        try:
            token = extract_bearer_token(authorization)
            revoke_session(settings.db_path, token)
        except HTTPException:
            pass
    return {"message": "Logged out successfully."}
