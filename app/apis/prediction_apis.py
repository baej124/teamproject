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

# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
