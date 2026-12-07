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
@router.get("", response_model=list[schemas.PatientResponse], summary="환자 목록 조회")
async def list_patients(
    name: str | None = Query(default=None, description="이름 검색어"),
    gender: Gender | None = Query(default=None, description="성별 필터: M / F"),
    min_age: int | None = Query(default=None, ge=0, description="최소 나이"),
    max_age: int | None = Query(default=None, ge=0, description="최대 나이"),
    current_user: User = Depends(require_approved),  # 승인된 사용자(대기자 제외)
    service: PatientService = Depends(get_patient_service),
):
    return await service.list_patients(name, gender, min_age, max_age)


@router.get(
    "/{patient_id}",
    response_model=schemas.PatientDetailResponse,
    summary="환자 상세 조회",
)
async def get_patient(
    patient_id: int,
    current_user: User = Depends(require_approved),
    service: PatientService = Depends(get_patient_service),
):
    return await service.get_patient(patient_id)
# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.patch("/{patient_id}", response_model=schemas.PatientResponse, summary="환자 정보 수정")
async def update_patient(
    patient_id: int,
    data: schemas.PatientUpdateRequest,
    current_user: User = Depends(require_approved),
    service: PatientService = Depends(get_patient_service),
):
    return await service.update(patient_id, data)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT, summary="환자 삭제 (진료기록·X-ray 함께 삭제)")
async def delete_patient(
    patient_id: int,
    current_user: User = Depends(require_approved),
    service: PatientService = Depends(get_patient_service),
):
    await service.delete(patient_id)
# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
