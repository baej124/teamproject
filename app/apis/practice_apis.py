# app/apis/practice_apis.py
# [뼈대] 팀장이 feature/practice-setup 브랜치에서 먼저 병합하는 파일
# 공통 코드(데이터, 검증 함수, 모델, router)만 들어 있고, API는 각자 아래 구역에 작성
import re
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix="/practice_api", tags=["practice_api"])

user_list = [
    {
        "id": 1,
        "name": "홍길동",
        "age": 24,
        "email": "gildong24@example.com",
        "password": "Password1234!!",
    },
    {
        "id": 2,
        "name": "장문복",
        "age": 21,
        "email": "moonluck12@example.com",
        "password": "Check1321!",
    },
    {
        "id": 3,
        "name": "임우진",
        "age": 31,
        "email": "limousine33@example.com",
        "password": "lwsPAssword12@",
    },
]


# ---------------------------------------------------------------
# 검증 규칙 (회원 추가 / 수정에서 함께 사용)
# ---------------------------------------------------------------
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
UPPERCASE_PATTERN = re.compile(r"[A-Z]")
SPECIAL_CHAR_PATTERN = re.compile(r"[^A-Za-z0-9]")


def check_password(password: str) -> str:
    if not 8 <= len(password) <= 20:
        raise ValueError("비밀번호는 8자 이상 20자 이하여야 합니다.")
    if not UPPERCASE_PATTERN.search(password):
        raise ValueError("비밀번호에 대문자가 1개 이상 포함되어야 합니다.")
    if not SPECIAL_CHAR_PATTERN.search(password):
        raise ValueError("비밀번호에 특수문자가 1개 이상 포함되어야 합니다.")
    return password


def check_email(email: str) -> str:
    if len(email) > 30:
        raise ValueError("이메일은 최대 30자까지 입력할 수 있습니다.")
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("이메일 형식이 올바르지 않습니다.")
    return email


def find_user(user_id: int) -> Optional[dict]:
    for user in user_list:
        if user["id"] == user_id:
            return user
    return None


def is_email_taken(email: str, exclude_id: Optional[int] = None) -> bool:
    return any(u["email"] == email and u["id"] != exclude_id for u in user_list)


# ---------------------------------------------------------------
# 요청 / 응답 모델
# ---------------------------------------------------------------
class UserResponse(BaseModel):
    """조회 결과로 돌려주는 형식 (비밀번호는 절대 응답에 넣지 않음)"""
    id: int
    name: str
    age: int
    email: str


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=10, examples=["김철수"])
    age: int = Field(..., ge=14, examples=[25])
    email: str = Field(..., examples=["chulsoo@example.com"])
    password: str = Field(..., examples=["Hello123!"])

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        return check_email(v)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        return check_password(v)


class UserUpdate(BaseModel):
    age: Optional[int] = Field(None, ge=14, examples=[30])
    email: Optional[str] = Field(None, examples=["new_mail@example.com"])
    password: Optional[str] = Field(None, examples=["NewPass99!"])

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        return v if v is None else check_email(v)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        return v if v is None else check_password(v)


# ===============================================================
# [API 1] 전체 회원 조회 (GET /practice_api/users)
# 담당: 팀원1(팀장) / 브랜치: feature/users-list
# ▼ 이 아래에 API 1 코드를 붙여 넣으세요 ▼


# ▲ API 1 작성 구역 끝 ▲


# ===============================================================
# [API 2] 특정 회원 조회 (GET /practice_api/users/{user_id})
# 담당: 팀원2 / 브랜치: feature/users-detail
# ▼ 이 아래에 API 2 코드를 붙여 넣으세요 ▼
@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    user = find_user(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 id의 회원을 찾을 수 없습니다.")
    return user
# ▲ API 2 작성 구역 끝 ▲


# ===============================================================
# [API 3] 회원 추가 (POST /practice_api/users)
# 담당: 팀원3 / 브랜치: feature/users-create
# ▼ 이 아래에 API 3 코드를 붙여 넣으세요 ▼


# ▲ API 3 작성 구역 끝 ▲


# ===============================================================
# [API 4] 회원 정보 수정 (PATCH /practice_api/users/{user_id})
# 담당: 팀원4 / 브랜치: feature/users-update
# ▼ 이 아래에 API 4 코드를 붙여 넣으세요 ▼
@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, body: UserUpdate):
    user = find_user(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 id의 회원을 찾을 수 없습니다.")
 
    update_data = body.model_dump(exclude_none=True)  # 입력된 항목만 꺼내기
    if not update_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="수정할 항목을 1개 이상 입력해주세요.")
 
    if "email" in update_data and is_email_taken(update_data["email"], exclude_id=user_id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="이미 사용 중인 이메일입니다.")
 
    user.update(update_data)
    return user


# ▲ API 4 작성 구역 끝 ▲


# ===============================================================
# [API 5] 회원 삭제 (DELETE /practice_api/users/{user_id})
# 담당: 팀원5 / 브랜치: feature/users-delete
# ▼ 이 아래에 API 5 코드를 붙여 넣으세요 ▼
feature/users-delete
@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    user = find_user(user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 id의 회원을 찾을 수 없습니다.")
    user_list.remove(user)
    return {"message": f"{user_id}번 회원이 삭제되었습니다."}

@router.delete("/users/{user_id}", response_model=UserResponse)
def delete_user(user_id: int):
    user = find_user(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"id가 {user_id}인 회원을 찾을 수 없습니다.",
        )
    user_list.remove(user)
    return user

main

# ▲ API 5 작성 구역 끝 ▲
