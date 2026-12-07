# =============================================================
# [팀장 · 공통] app/schemas/user.py  →  요청/응답 양식 (Pydantic)
#  - 공통 응답 양식은 팀장이 미리 만들어 둬요 (여러 팀원이 같이 써요).
#  - 각자 필요한 "요청 양식"만 자기 작성 구역에 추가해요.
# =============================================================
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.enums import Department, Gender, Role


class UserResponse(BaseModel):
    """회원 정보 응답 (회원가입, 회원 목록, 권한 변경에 사용)"""
    model_config = ConfigDict(from_attributes=True)   # DB 객체 → 응답 변환 허용

    id: int
    email: str | None
    name: str | None
    department: Department
    gender: Gender
    phone_number: str | None
    role: Role
    is_active: bool


class MyPageResponse(BaseModel):
    """마이페이지 응답 (내 정보 조회, 내 정보 수정에 사용)"""
    model_config = ConfigDict(from_attributes=True)

    name: str | None
    email: str | None
    department: Department
    gender: Gender
    phone_number: str | None
    role: Role


class TokenResponse(BaseModel):
    """access 토큰 응답 (로그인, 토큰 재발급에 사용)"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int                                    # 초 단위 (30분 = 1800)


class MessageResponse(BaseModel):
    """처리 결과 메시지 응답"""
    detail: str


# ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class LoginRequest(BaseModel):
    """[로그인] 요청 양식"""
    email: EmailStr
    password: str
 
 
class LoginUser(BaseModel):
    """[로그인] 응답 안의 사용자 정보"""
    model_config = ConfigDict(from_attributes=True)
 
    id: int
    email: str | None
    name: str | None
    role: Role
 
 
class LoginResponse(TokenResponse):
    """[로그인] 응답: access 토큰 + 사용자 정보"""
    user: LoginUser

# ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class SignupRequest(BaseModel):
    """[회원가입] 요청 양식"""
    email: EmailStr                                    # 이메일 형식 자동 검사
    password: str = Field(min_length=8, max_length=64)
    name: str = Field(min_length=1, max_length=20)
    department: Department                             # MEDICAL / DEV / RESEARCH
    gender: Gender                                     # M / F
    phone_number: str = Field(min_length=9, max_length=20)
# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class UserUpdateRequest(BaseModel):
    """[회원 정보 수정] 요청 양식: 보낸 항목만 수정 (Partial)"""
    department: Department | None = None
    phone_number: str | None = Field(default=None, min_length=9, max_length=20)


class PasswordChangeRequest(BaseModel):
    """[비밀번호 변경] 요청 양식"""
    old_password: str
    new_password: str = Field(min_length=8, max_length=64)
# ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class RoleUpdateRequest(BaseModel):
    """[권한 변경] 요청 양식"""
    role: Role                                         # PENDING / STAFF / ADMIN
# ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
