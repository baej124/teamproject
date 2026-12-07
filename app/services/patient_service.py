# =============================================================
# [팀장 · 공통] app/services/patient_service.py  →  환자 업무 규칙
# =============================================================
from fastapi import HTTPException, status

from app.core.files import delete_upload_file
from app.models.enums import Gender
from app.models.patient import Patient
from app.repositories.patient_repository import PatientRepository
from app.schemas import patient as schemas


class PatientService:
    def __init__(self, repo: PatientRepository):
        self.repo = repo

    async def _get_or_404(self, patient_id: int) -> Patient:
        """환자 찾기. 없으면 404 (조회·수정·삭제에서 함께 사용)"""
        patient = await self.repo.get_by_id(patient_id)
        if patient is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "환자를 찾을 수 없습니다.")
        return patient

    # ▼▼▼ [팀원1 · 팀장] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def create(self, data: "schemas.PatientCreateRequest") -> Patient:
        """[환자 등록] 입력값으로 환자 만들어 저장"""
        patient = Patient(**data.model_dump())
        return await self.repo.save(patient)
    # ▲▲▲ [팀원1 · 팀장] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
    async def list_patients(self, name: str | None, gender: Gender | None,
                        min_age: int | None, max_age: int | None) -> list[Patient]:
        """[환자 목록] 나이 범위가 거꾸로면 400"""
        if min_age is not None and max_age is not None and min_age > max_age:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "최소 나이가 최대 나이보다 클 수 없습니다.")
        return await self.repo.search(name, gender, min_age, max_age)

    async def get_patient(self, patient_id: int) -> Patient:
        """[환자 상세 조회]"""
        return await self._get_or_404(patient_id)
    # ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

    # ▼▼▼ [팀원3] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

    # ▲▲▲ [팀원3] 작성 구역 끝 ▲▲▲
