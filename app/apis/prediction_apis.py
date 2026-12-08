# =============================================================
# [팀장 · 공통] app/apis/prediction_apis.py  →  AI 폐렴 예측 API
#  주소: /api/v1/medical-records/{record_id}/predictions
# =============================================================
from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_prediction_service, require_approved
from app.models.user import User
from app.schemas import prediction as schemas
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/api/v1/medical-records", tags=["predictions"])


# ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.get(
    "/{record_id}/predictions",
    response_model=list[schemas.PredictionResponse],
    summary="AI 폐렴 예측 결과 목록 조회",
)
async def list_predictions(
    record_id: int,
    current_user: User = Depends(
        require_approved
    ),  # 의료진·개발팀·연구진 (대기자 제외)
    service: PredictionService = Depends(get_prediction_service),
):
    return await service.list_predictions(record_id)
# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
