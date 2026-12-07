# =============================================================
# [팀장 · 공통] app/apis/auth_apis.py  →  인증 API (로그인, 토큰 재발급, 로그아웃)
#  주소는 모두 /api/v1/auth 로 시작해요.
# =============================================================
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status

from app.core.config import settings
from app.core.dependencies import get_current_user, get_user_service
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.user import User
from app.schemas import user as schemas
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

REFRESH_COOKIE_NAME = "refresh_token"


def set_refresh_cookie(response: Response, user_id: int) -> None:
    """refresh 토큰을 HttpOnly 쿠키로 심기 (자바스크립트에서 못 읽어서 안전)"""
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=create_refresh_token(user_id),
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,   # 7일(초)
    )


def make_token_response(user_id: int) -> dict:
    """access 토큰 응답 내용 만들기"""
    return {
        "access_token": create_access_token(user_id),
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,      # 1800초
    }


# ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.post("/login", response_model=schemas.LoginResponse, summary="로그인")
async def login(
    data: schemas.LoginRequest,
    response: Response,
    service: UserService = Depends(get_user_service),
):
    user = await service.login(data)
    set_refresh_cookie(response, user.id)                  # refresh 토큰 → HttpOnly 쿠키
    return {**make_token_response(user.id), "user": user}  # access 토큰 → 응답 본문

# ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.post("/token/refresh", response_model=schemas.TokenResponse, summary="access 토큰 재발급")
async def refresh_access_token(
    refresh_token: str | None = Cookie(default=None),   # 쿠키 이름이 refresh_token 인 값을 자동으로 꺼냄
    service: UserService = Depends(get_user_service),
):
    if not refresh_token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "다시 로그인해 주세요.")
    payload = decode_token(refresh_token, expected_type="refresh")   # 만료·위조면 401
    user = await service.get_user_for_refresh(payload["user_id"])
    return make_token_response(user.id)


@router.post("/token/refresh", response_model=schemas.TokenResponse, summary="access 토큰 재발급")
async def refresh_access_token(
    refresh_token: str | None = Cookie(default=None),
    service: UserService = Depends(get_user_service),
):
    if not refresh_token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "다시 로그인해 주세요.")
    payload = decode_token(refresh_token, expected_type="refresh")
    user = await service.get_user_for_refresh(payload["user_id"])
    return make_token_response(user.id)


@router.post("/logout", response_model=schemas.MessageResponse, summary="로그아웃")
async def logout(response: Response, current_user: User = Depends(get_current_user)):
    response.delete_cookie(REFRESH_COOKIE_NAME)
    return {"detail": "로그아웃되었습니다."}
# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
