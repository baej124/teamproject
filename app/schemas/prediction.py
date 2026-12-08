# =============================================================
# [팀장 · 공통] app/schemas/prediction.py  →  AI 예측 결과 응답 양식
# =============================================================
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict

# DB 의 heatmap_url 칸은 비워 둘 수 없어서 Heatmap 이 없으면 "" 로 저장 → 응답에서는 null 로 보여 줘요
EmptyToNone = BeforeValidator(lambda value: value or None)


class PredictionResponse(BaseModel):
    """예측 결과 하나 (요구사항: 고유 ID, 폐렴 여부, Confidence, Heatmap URL, 예측 수행 일시, 사용한 모델)"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    record_id: int
    is_pneumonia: bool
    confidence: float                        # 0 ~ 1, 예측한 쪽(폐렴 또는 정상)에 대한 확신
    heatmap_url: Annotated[str | None, EmptyToNone]
    ai_model: str
    created_at: datetime


class PredictionRunResponse(PredictionResponse):
    """예측 실행 응답: 저장돼 있던 결과를 재사용했는지(cached)도 알려 줌"""
    cached: bool
