# =============================================================
# [팀장 · 공통] app/schemas/medical_record.py  →  진료기록 요청/응답 양식
# =============================================================
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict


class XrayImageResponse(BaseModel):
    """X-ray 이미지 한 장"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_url: str                 # 브라우저에서 http://127.0.0.1:8000 + image_url 로 열 수 있어요
    shooting_datetime: datetime


class MedicalRecordDetailResponse(BaseModel):
    """진료기록 상세 응답 (진료기록 등록, 상세 조회에 사용)"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    chart_number: str
    symptoms: str
    xray_images: list[XrayImageResponse]
    created_at: datetime


# ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
SYMPTOMS_PREVIEW_LENGTH = 100


def shorten_symptoms(text: str) -> str:
    """[진료기록 목록] 증상이 100자를 넘으면 앞 100자 + … 로 줄이기"""
    if len(text) <= SYMPTOMS_PREVIEW_LENGTH:
        return text
    return text[:SYMPTOMS_PREVIEW_LENGTH] + "…"


class MedicalRecordListItem(BaseModel):
    """[진료기록 목록] 항목 하나"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    chart_number: str
    symptoms: Annotated[str, AfterValidator(shorten_symptoms)]   # 응답 만들 때 자동으로 줄여 줘요
    created_at: datetime

# ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲
