# =============================================================
# [팀장 · 공통] app/repositories/user_repository.py  →  창고 관리인 (DB 조회·저장만)
#  - 템플릿이 비동기(async) 라서 DB 작업 앞에 await 를 붙여요.
#  - 여러 팀원이 쓰는 조회/저장 함수는 팀장이 미리 만들어 둬요.
# =============================================================
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import Department
from app.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email))

    async def get_by_phone(self, phone_number: str) -> User | None:
        return await self.db.scalar(select(User).where(User.phone_number == phone_number))

    async def save(self, user: User) -> User:
        """새로 만들거나 고친 유저를 저장 (add → commit → refresh)"""
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    # ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def delete(self, user: User) -> None:
        """[회원 탈퇴] 유저를 DB 에서 즉시 삭제"""
        await self.db.delete(user)
        await self.db.commit()
    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def search(self, search: str | None, department: Department | None) -> list[User]:
        """[회원 목록] 이메일·이름 검색 + 부서 필터"""
        stmt = select(User)
        if search:                                         # 이메일 또는 이름에 검색어가 들어간 회원
            stmt = stmt.where(or_(User.email.contains(search), User.name.contains(search)))
        if department:                                     # 부서 필터
            stmt = stmt.where(User.department == department)
        result = await self.db.scalars(stmt.order_by(User.id))
        return list(result.all())
    # ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
