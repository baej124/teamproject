# =============================================================
# [팀장 · 공통] app/services/prediction_service.py  →  AI 예측 업무 규칙
# =============================================================
from decimal import Decimal
from pathlib import Path

from fastapi import HTTPException, status
from starlette.concurrency import run_in_threadpool

from app.core.files import save_heatmap_image, url_to_path
from app.models.ai_analysis_result import AiAnalysisResult
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.repositories.prediction_repository import PredictionRepository
from worker.heatmap import make_heatmap
from worker.model import MODEL_NAME, get_predictor


class PredictionService:
    def __init__(self, repo: PredictionRepository, record_repo: MedicalRecordRepository):
        self.repo = repo
        self.record_repo = record_repo

    async def _check_record(self, record_id: int) -> None:
        """진료기록이 있는지 확인. 없으면 404"""
        if await self.record_repo.get_by_id(record_id) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "진료기록을 찾을 수 없습니다.")

    async def _xray_path(self, record_id: int) -> Path:
        """진료기록에 저장된 X-ray 이미지 파일 경로 (6일차 진료기록 등록 때 올린 이미지)"""
        images = await self.record_repo.get_images(record_id)
        if not images:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "이 진료기록에는 X-ray 이미지가 없습니다.")
        path = url_to_path(images[0].image_url)
        if path is None or not path.is_file():
            raise HTTPException(status.HTTP_404_NOT_FOUND, "X-ray 이미지 파일을 찾을 수 없습니다.")
        return path

    @staticmethod
    def _make_heatmap_url(image_path: Path) -> str:
        """Heatmap 을 만들어 저장하고 주소를 돌려줌. 아직 없으면 "" (선택사항)"""
        image = make_heatmap(image_path)
        return save_heatmap_image(image) if image is not None else ""

    # ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def list_predictions(self, record_id: int) -> list[AiAnalysisResult]:
        """[예측 결과 목록] 진료기록이 없으면 404"""
        await self._check_record(record_id)
        return await self.repo.list_by_record(record_id)
    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
