# =============================================================
# [팀장 · 공통] app/repositories/prediction_repository.py  →  예측 결과 DB 조회·저장
# =============================================================
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ai_analysis_result import AiAnalysisResult


class PredictionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def save(self, result: AiAnalysisResult) -> AiAnalysisResult:
        self.db.add(result)
        await self.db.commit()
        await self.db.refresh(result)
        return result

    # ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
