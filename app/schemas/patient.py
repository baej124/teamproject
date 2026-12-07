# =============================================================
# [팀장 · 공통] app/schemas/patient.py  →  환자 요청/응답 양식
# =============================================================
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import Gender

# 휴대폰 번호: 숫자만 10~11자리, 01 로 시작 (예: 01012345678). DB 칸이 11자라 하이픈(-) 없이 저장해요.
PHONE_PATTERN = r"^01[016789][0-9]{7,8}$"


class PatientResponse(BaseModel):
    """환자 응답 (등록, 목록, 수정에 사용)"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    gender: Gender | None
    phone: str
    created_at: datetime
    updated_at: datetime | None


# ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class PatientCreateRequest(BaseModel):
    """[환자 등록] 요청 양식 (모두 필수)"""
    name: str = Field(min_length=1, max_length=30)
    age: int = Field(ge=0, le=150)
    gender: Gender                                     # M / F
    phone: str = Field(pattern=PHONE_PATTERN, examples=["01012345678"])
# ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class PatientDetailResponse(BaseModel):
    """[환자 상세 조회] 응답 (요구사항: 이름, 성별, 연락처, 나이)"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    gender: Gender | None
    phone: str
    age: int
# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
class PatientUpdateRequest(BaseModel):
    """[환자 정보 수정] 요청 양식: 보낸 항목만 수정 (이름, 연락처만 가능)"""
    name: str | None = Field(default=None, min_length=1, max_length=30)
    phone: str | None = Field(default=None, pattern=PHONE_PATTERN, examples=["01012345678"])
# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
