# =============================================================
# [팀장 · 공통] app/services/user_service.py  →  원무과 (업무 규칙 판단)
#  - 각자 맡은 API 의 "규칙"을 자기 작성 구역에 메서드로 추가해요.
#  - DB 는 직접 만지지 않고 self.repo 에게 부탁만 해요.
# =============================================================
from fastapi import HTTPException, status

from app.core.security import hash_password, verify_password
from app.models.enums import Department, Role
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas import user as schemas


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    # ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    # ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def login(self, data: "schemas.LoginRequest") -> User:
        """[로그인] 이메일·비밀번호 확인 → 비활성 계정이면 거부"""
        user = await self.repo.get_by_email(data.email)
        # 이메일이 없거나 비밀번호가 틀리면 똑같은 메시지 (어느 쪽이 틀렸는지 알려 주지 않기)
        if user is None or not verify_password(data.password, user.hashed_password):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "이메일 또는 비밀번호가 일치하지 않습니다.")
        if not user.is_active:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "비활성화된 사용자입니다.")
        return user

    # ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def list_users(self, search: str | None, department: Department | None) -> list[User]:
        """[회원 목록] 조건에 맞는 회원 찾기"""
        return await self.repo.search(search, department)
    
    async def change_role(self, user_id: int, role: Role) -> User:
        """[권한 변경] 대상 회원의 권한 바꾸기"""
        user = await self.repo.get_by_id(user_id)
        if user is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "회원을 찾을 수 없습니다.")
        user.role = role
        return await self.repo.save(user)
    
    # ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
