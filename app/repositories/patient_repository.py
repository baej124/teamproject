# =============================================================
# [팀장 · 공통] app/repositories/patient_repository.py  →  환자 DB 조회·저장
# =============================================================
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import Gender
from app.models.medical_record import MedicalRecord
from app.models.patient import Patient
from app.models.xray_image import XrayImage


class PatientRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, patient_id: int) -> Patient | None:
        return await self.db.get(Patient, patient_id)

    async def save(self, patient: Patient) -> Patient:
        """새로 만들거나 고친 환자 저장 (add → commit → refresh)"""
        self.db.add(patient)
        await self.db.commit()
        await self.db.refresh(patient)
        return patient

    # ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def search(
        self,
        name: str | None,
        gender: Gender | None,
        min_age: int | None,
        max_age: int | None,
    ) -> list[Patient]:
        """[환자 목록] 이름 검색 + 성별·나이 범위 필터 (최근 등록 순)"""
        stmt = select(Patient)
        if name:
            stmt = stmt.where(Patient.name.contains(name))
        if gender:
            stmt = stmt.where(Patient.gender == gender)
        if min_age is not None:
            stmt = stmt.where(Patient.age >= min_age)
        if max_age is not None:
            stmt = stmt.where(Patient.age <= max_age)
        result = await self.db.scalars(stmt.order_by(Patient.id.desc()))
        return list(result.all())
    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def get_xray_image_urls(self, patient_id: int) -> list[str]:
        """[환자 삭제] 이 환자의 모든 X-ray 이미지 주소 (파일까지 지우려고)"""
        stmt = (
            select(XrayImage.image_url)
            .join(MedicalRecord, XrayImage.record_id == MedicalRecord.id)
            .where(MedicalRecord.patient_id == patient_id)
        )
        result = await self.db.scalars(stmt)
        return list(result.all())

    async def delete(self, patient: Patient) -> None:
        """[환자 삭제] DB 에서 삭제 → 외래키 CASCADE 로 진료기록·X-ray·AI 결과도 함께 삭제"""
        await self.db.delete(patient)
        await self.db.commit()
    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
