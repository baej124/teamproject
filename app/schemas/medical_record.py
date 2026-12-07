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

# ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲
