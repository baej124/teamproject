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
    async def list_by_record(self, record_id: int) -> list[AiAnalysisResult]:
        """[예측 결과 목록] 진료기록의 예측 결과 (최근 순)"""
        result = await self.db.scalars(
            select(AiAnalysisResult)
            .where(AiAnalysisResult.record_id == record_id)
            .order_by(AiAnalysisResult.created_at.desc(), AiAnalysisResult.id.desc())
        )
        return list(result.all())
    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def get_by_record_and_model(self, record_id: int, ai_model: str) -> AiAnalysisResult | None:
        """[AI 예측] 같은 진료기록 + 같은 모델로 저장된 결과 (있으면 재사용)"""
        return await self.db.scalar(
            select(AiAnalysisResult)
            .where(AiAnalysisResult.record_id == record_id, AiAnalysisResult.ai_model == ai_model)
            .order_by(AiAnalysisResult.id.desc())
        )

    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
