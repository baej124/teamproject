# =============================================================
# [팀장 · 공통] app/apis/patient_apis.py  →  환자 API (주소: /api/v1/patients)
# =============================================================
from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import get_patient_service, require_approved, require_medical
from app.models.enums import Gender
from app.models.user import User
from app.schemas import patient as schemas
from app.services.patient_service import PatientService

router = APIRouter(prefix="/api/v1/patients", tags=["patients"])


# ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.post("", response_model=schemas.PatientResponse, status_code=status.HTTP_201_CREATED, summary="환자 등록 (의료진)")
async def create_patient(
    data: schemas.PatientCreateRequest,
    current_user: User = Depends(require_medical),       # 의료진(또는 어드민)만
    service: PatientService = Depends(get_patient_service),
):
    return await service.create(data)
# ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
