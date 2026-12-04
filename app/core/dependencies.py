# =============================================================
# [팀장 · 공통] app/core/dependencies.py
#  API 함수에서 Depends(...) 로 받아 쓰는 "준비물" 모음이에요.
#   - get_user_service : DB 세션 → Repository → Service 조립
#   - get_current_user : Authorization 헤더의 access 토큰으로 "로그인한 유저" 찾기
#   - require_admin    : 로그인한 유저가 ADMIN 인지 확인
# =============================================================
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.databases import async_get_db
from app.core.security import decode_token
from app.models.enums import Role
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService

# Swagger 오른쪽 위 [Authorize] 버튼으로 토큰을 넣을 수 있게 해 줘요.
bearer_scheme = HTTPBearer(auto_error=False)


def get_user_service(db: AsyncSession = Depends(async_get_db)) -> UserService:
    return UserService(UserRepository(db))


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(async_get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "로그인이 필요합니다.")
    payload = decode_token(credentials.credentials, expected_type="access")
    user = await db.get(User, payload["user_id"])
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "로그인이 필요합니다.")
    return user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "관리자만 접근할 수 있습니다.")
    return current_user
