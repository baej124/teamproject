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

# ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
