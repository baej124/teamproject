# =============================================================
# [팀장 · 공통] app/core/dependencies.py
#  API 함수에서 Depends(...) 로 받아 쓰는 "준비물" 모음이에요.
#   - get_user_service : DB 세션 → Repository → Service 조립
#   - get_current_user : Authorization 헤더의 access 토큰으로 "로그인한 유저" 찾기
#   - require_admin    : 로그인한 유저가 ADMIN 인지 확인
# =============================================================
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db.databases import async_get_db
from app.core.security import decode_token
from app.models.enums import Role
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService

# ---- [6일차 추가] 파일 위쪽 import 줄들 아래에 붙여 넣기 ----
from app.models.enums import Department
from app.repositories.medical_record_repository import MedicalRecordRepository
from app.repositories.patient_repository import PatientRepository
from app.services.medical_record_service import MedicalRecordService
from app.services.patient_service import PatientService

# ---- [7일차 추가] 위쪽 import 줄들 아래에 붙여 넣기 ----
from app.repositories.prediction_repository import PredictionRepository
from app.services.prediction_service import PredictionService


# Swagger 오른쪽 위 [Authorize] 버튼으로 토큰을 넣을 수 있게 해 줘요.
bearer_scheme = HTTPBearer(auto_error=False)


def get_user_service(db: AsyncSession = Depends(async_get_db)) -> UserService:
    return UserService(UserRepository(db))


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(async_get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "로그인이 필요합니다.")
    payload = decode_token(credentials.credentials, expected_type="access")
    user = await db.get(User, payload["user_id"])
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "로그인이 필요합니다.")
    return user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "관리자만 접근할 수 있습니다.")
    return current_user

# ---- [6일차 추가] 파일 맨 아래에 붙여 넣기 ----
async def require_approved(current_user: User = Depends(get_current_user)) -> User:
    """승인된 사용자(STAFF, ADMIN)만 통과. 대기자(PENDING)는 403"""
    if current_user.role not in (Role.STAFF, Role.ADMIN):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "승인된 사용자만 접근할 수 있습니다. 관리자에게 권한 승인을 요청해 주세요.")
    return current_user
 
 
async def require_medical(current_user: User = Depends(require_approved)) -> User:
    """의료진(부서 MEDICAL)만 통과. 어드민은 부서와 상관없이 통과"""
    if current_user.role != Role.ADMIN and current_user.department != Department.MEDICAL:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "의료진만 등록할 수 있습니다.")
    return current_user
 
 
def get_patient_service(db: AsyncSession = Depends(async_get_db)) -> PatientService:
    return PatientService(PatientRepository(db))
 
 
def get_medical_record_service(db: AsyncSession = Depends(async_get_db)) -> MedicalRecordService:
    return MedicalRecordService(MedicalRecordRepository(db), PatientRepository(db))


# ---- [7일차 추가] 파일 맨 아래에 붙여 넣기 ----
def get_prediction_service(db: AsyncSession = Depends(async_get_db)) -> PredictionService:
    return PredictionService(PredictionRepository(db), MedicalRecordRepository(db))