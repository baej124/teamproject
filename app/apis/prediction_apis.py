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
@router.post("/{record_id}/predictions", response_model=schemas.PredictionRunResponse,
             status_code=status.HTTP_201_CREATED, summary="AI 폐렴 예측 (저장된 결과가 있으면 재사용)")
async def predict_pneumonia(
    record_id: int,
    response: Response,
    current_user: User = Depends(require_approved),     # 의료진·개발팀·연구진 (대기자 제외)
    service: PredictionService = Depends(get_prediction_service),
):
    analysis, cached = await service.predict(record_id)
    if cached:
        response.status_code = status.HTTP_200_OK          # 새로 만든 게 아니라 저장된 결과 → 200
    return {**schemas.PredictionResponse.model_validate(analysis).model_dump(), "cached": cached}
# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
