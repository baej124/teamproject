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
    async def signup(self, data: "schemas.SignupRequest") -> User:
        """[회원가입] 이메일·휴대폰 중복 확인 → 비밀번호 해시 → 저장 (권한은 대기자)"""
        if await self.repo.get_by_email(data.email):
            raise HTTPException(status.HTTP_409_CONFLICT, "이미 가입된 이메일입니다.")
        if await self.repo.get_by_phone(data.phone_number):
            raise HTTPException(status.HTTP_409_CONFLICT, "이미 등록된 휴대폰 번호입니다.")
        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),   # 평문 저장 금지!
            name=data.name,
            department=data.department,
            gender=data.gender,
            phone_number=data.phone_number,
            role=Role.PENDING,                              # 가입 직후에는 대기자
            is_active=True,
        )
        return await self.repo.save(user)

    async def withdraw(self, user: User) -> None:
        """[회원 탈퇴] 본인 계정 삭제"""
        await self.repo.delete(user)
    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    async def get_user_for_refresh(self, user_id: int) -> User:
        """[토큰 재발급] refresh 토큰 주인이 아직 있고 활성 상태인지 확인"""
        user = await self.repo.get_by_id(user_id)
        if user is None or not user.is_active:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "다시 로그인해 주세요.")
        return user
    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def update_me(self, user: User, data: "schemas.UserUpdateRequest") -> User:
        """[회원 정보 수정] 보낸 항목만 바꾸기"""
        changes = data.model_dump(exclude_unset=True, exclude_none=True)  # 입력한 항목만 꺼내기
        if not changes:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "수정할 항목을 1개 이상 입력해 주세요.")

        new_phone = changes.get("phone_number")
        if new_phone and new_phone != user.phone_number and await self.repo.get_by_phone(new_phone):
            raise HTTPException(status.HTTP_409_CONFLICT, "이미 등록된 휴대폰 번호입니다.")

        for field, value in changes.items():
            setattr(user, field, value)
        return await self.repo.save(user)

    async def change_password(self, user: User, data: "schemas.PasswordChangeRequest") -> None:
        """[비밀번호 변경] 기존 비밀번호 확인 → 새 비밀번호 해시해서 저장"""
        if not verify_password(data.old_password, user.hashed_password):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "기존 비밀번호가 일치하지 않습니다.")
        if data.old_password == data.new_password:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "새 비밀번호가 기존 비밀번호와 같습니다.")

        user.hashed_password = hash_password(data.new_password)
        await self.repo.save(user)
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
