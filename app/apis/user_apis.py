# =============================================================
# [팀장 · 공통] app/apis/user_apis.py  →  회원 API
#  주소는 모두 /api/v1/users 로 시작해요.
# =============================================================
from fastapi import APIRouter, Depends, Query, Response, status

from app.core.dependencies import get_current_user, get_user_service, require_admin
from app.models.enums import Department
from app.models.user import User
from app.schemas import user as schemas
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/users", tags=["users"])


# ▼▼▼ [팀원2] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼
@router.get("", response_model=list[schemas.UserResponse], summary="회원 목록 조회 (어드민)")
async def list_users(
    search: str | None = Query(default=None, description="이메일 또는 이름 검색어"),
    department: Department | None = Query(default=None, description="부서 필터"),
    admin: User = Depends(require_admin),             # ADMIN 이 아니면 403
    service: UserService = Depends(get_user_service),
):
    return await service.list_users(search, department)


@router.patch("/{user_id}/role", response_model=schemas.UserResponse, summary="회원 권한 변경 (어드민)")
async def change_user_role(
    user_id: int,
    data: schemas.RoleUpdateRequest,
    admin: User = Depends(require_admin),
    service: UserService = Depends(get_user_service),
):
    return await service.change_role(user_id, data.role)
# ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
