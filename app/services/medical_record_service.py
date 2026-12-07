# =============================================================
# [팀장 · 공통] app/services/medical_record_service.py  →  진료기록 업무 규칙
# =============================================================
from datetime import datetime

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.exc import IntegrityError

from app.core.files import delete_upload_file, save_xray_image
from app.models.medical_record import MedicalRecord
from app.models.user import User
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.repositories.patient_repository import PatientRepository


class MedicalRecordService:
    def __init__(self, repo: MedicalRecordRepository, patient_repo: PatientRepository):
        self.repo = repo
        self.patient_repo = patient_repo

    async def _check_patient(self, patient_id: int) -> None:
        """환자가 있는지 확인. 없으면 404"""
        if await self.patient_repo.get_by_id(patient_id) is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "환자를 찾을 수 없습니다.")

    async def get_detail(self, record_id: int) -> dict:
        """진료기록 + X-ray 이미지 묶어서 돌려주기 (등록, 상세 조회에서 함께 사용)"""
        record = await self.repo.get_by_id(record_id)
        if record is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "진료기록을 찾을 수 없습니다.")
        return {
            "id": record.id,
            "patient_id": record.patient_id,
            "chart_number": record.chart_number,
            "symptoms": record.symptoms,
            "xray_images": await self.repo.get_images(record_id),
            "created_at": record.created_at,
        }

    # ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def list_records(self, patient_id: int) -> list[MedicalRecord]:
        """[진료기록 목록] 환자가 없으면 404"""
        await self._check_patient(patient_id)
        return await self.repo.list_by_patient(patient_id)

    # ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
