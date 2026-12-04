# =============================================================
# [팀장 · 공통] app/core/security.py
#  비밀번호 해시와 JWT 토큰을 다루는 도구 모음이에요.
#   - 비밀번호: 평문 저장 금지 → Argon2 로 해시해서 저장 (pwdlib)
#   - JWT: 로그인하면 access(30분) / refresh(7일) 토큰을 발급 (PyJWT)
#   - 토큰 안(payload)에는 최소 식별 정보인 user_id 만 넣어요.
#     (exp: 만료 시각, type: access/refresh 구분 은 토큰이 동작하는 데 필요한 정보)
# =============================================================
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException, status
from pwdlib import PasswordHash

from app.core.config import settings

# Argon2 를 쓰는 비밀번호 해시 도구
password_hash = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """평문 비밀번호 → 해시 문자열 (DB 의 hashed_password 에 저장)"""
    return password_hash.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str | None) -> bool:
    """입력한 비밀번호가 저장된 해시와 맞는지 확인"""
    if not hashed_password:
        return False
    return password_hash.verify(plain_password, hashed_password)


def _create_token(user_id: int, token_type: str, expires_delta: timedelta) -> str:
    payload = {
        "user_id": user_id,                                   # 최소 식별 정보
        "type": token_type,                                   # "access" 또는 "refresh"
        "exp": datetime.now(timezone.utc) + expires_delta,    # 만료 시각
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: int) -> str:
    """access 토큰: 30분짜리, API 호출할 때 Authorization 헤더에 담아 보냄"""
    return _create_token(user_id, "access", timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))


def create_refresh_token(user_id: int) -> str:
    """refresh 토큰: 7일짜리, HttpOnly 쿠키로만 주고받음 (access 재발급용)"""
    return _create_token(user_id, "refresh", timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))


def decode_token(token: str, expected_type: str) -> dict:
    """토큰을 검사하고 payload 를 돌려줌. 문제가 있으면 401 오류."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "토큰이 만료되었습니다. 다시 로그인해 주세요.")
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "유효하지 않은 토큰입니다.")
    if payload.get("type") != expected_type:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "유효하지 않은 토큰입니다.")
    return payload
