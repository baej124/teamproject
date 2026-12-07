# =============================================================
# [팀장 · 공통] app/apis/medical_record_apis.py  →  진료기록 API
#  - 환자별 진료기록:  /api/v1/patients/{patient_id}/medical-records
#  - 진료기록 하나:    /api/v1/medical-records/{record_id}
# =============================================================
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.core.dependencies import get_medical_record_service, require_approved, require_medical
from app.models.user import User
from app.schemas import medical_record as schemas
from app.services.medical_record_service import MedicalRecordService

router = APIRouter(prefix="/api/v1", tags=["medical-records"])


# ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.get("/patients/{patient_id}/medical-records", response_model=list[schemas.MedicalRecordListItem],
            summary="진료기록 목록 조회")
async def list_medical_records(
    patient_id: int,
    current_user: User = Depends(require_approved),
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    return await service.list_records(patient_id)


@router.get("/medical-records/{record_id}", response_model=schemas.MedicalRecordDetailResponse,
            summary="진료기록 상세 조회")
async def get_medical_record(
    record_id: int,
    current_user: User = Depends(require_approved),
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    return await service.get_detail(record_id)

# ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.post("/patients/{patient_id}/medical-records", response_model=schemas.MedicalRecordDetailResponse,
             status_code=status.HTTP_201_CREATED, summary="진료기록 등록 (의료진, X-ray 이미지 포함)")
async def create_medical_record(
    patient_id: int,
    chart_number: str = Form(..., description="진료 차트 번호 (중복 불가)"),
    symptoms: str = Form(..., description="진료된 증상"),
    xray_image: UploadFile = File(..., description="흉부 X-ray 이미지 (PNG/JPG, 10MB 이하)"),
    shooting_datetime: datetime | None = Form(default=None, description="촬영 일시 (비우면 지금 시각)"),
    current_user: User = Depends(require_medical),       # 의료진(또는 어드민)만
    service: MedicalRecordService = Depends(get_medical_record_service),
):
    return await service.create_record(patient_id, chart_number, symptoms, xray_image, shooting_datetime, current_user)
# ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
