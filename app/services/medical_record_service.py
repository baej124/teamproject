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
    async def create_record(self, patient_id: int, chart_number: str, symptoms: str,
                            xray_image: UploadFile, shooting_datetime: datetime | None, uploader: User) -> dict:
        """[진료기록 등록] 환자 확인 → 입력 확인 → 이미지 저장 → DB 저장"""
        await self._check_patient(patient_id)
        chart_number, symptoms = chart_number.strip(), symptoms.strip()
        if not chart_number or not symptoms:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "차트 번호와 증상을 입력해 주세요.")
        if len(chart_number) > 50:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "차트 번호는 50자 이하로 입력해 주세요.")
        if await self.repo.get_by_chart_number(chart_number):
            raise HTTPException(status.HTTP_409_CONFLICT, "이미 등록된 차트 번호입니다.")

        image_url = await save_xray_image(xray_image)          # 형식·크기 확인 후 uploads/xray 에 저장
        record = MedicalRecord(patient_id=patient_id, chart_number=chart_number, symptoms=symptoms)
        try:
            record = await self.repo.create_with_xray(record, image_url, shooting_datetime or datetime.now(), uploader.id)
        except IntegrityError:
            delete_upload_file(image_url)                       # DB 저장 실패 → 방금 저장한 파일도 지우기
            raise HTTPException(status.HTTP_409_CONFLICT, "이미 등록된 차트 번호입니다.")
        except Exception:
            delete_upload_file(image_url)
            raise
        return await self.get_detail(record.id)
    # ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
