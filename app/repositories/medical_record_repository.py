# =============================================================
# [팀장 · 공통] app/repositories/medical_record_repository.py  →  진료기록 DB 조회·저장
# =============================================================
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.medical_record import MedicalRecord
from app.models.xray_image import XrayImage


class MedicalRecordRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, record_id: int) -> MedicalRecord | None:
        return await self.db.get(MedicalRecord, record_id)

    async def get_images(self, record_id: int) -> list[XrayImage]:
        """진료기록에 딸린 X-ray 이미지들"""
        result = await self.db.scalars(
            select(XrayImage).where(XrayImage.record_id == record_id).order_by(XrayImage.id)
        )
        return list(result.all())

    # ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def list_by_patient(self, patient_id: int) -> list[MedicalRecord]:
        """[진료기록 목록] 환자의 진료기록 (최근 순)"""
        result = await self.db.scalars(
            select(MedicalRecord)
            .where(MedicalRecord.patient_id == patient_id)
            .order_by(MedicalRecord.created_at.desc(), MedicalRecord.id.desc())
        )
        return list(result.all())

    # ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
