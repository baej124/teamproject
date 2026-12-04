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

@router.post(
    "/signup",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="회원가입",
)
async def signup(
    data: schemas.SignupRequest,
    service: UserService = Depends(get_user_service),
):
    return await service.signup(data)


@router.get("/me", response_model=schemas.MyPageResponse, summary="마이페이지 조회")
async def get_my_page(current_user: User = Depends(get_current_user)):
    return current_user  # 로그인한 유저 정보 그대로


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT, summary="회원 탈퇴")
async def withdraw(
    response: Response,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
):
    await service.withdraw(current_user)
    response.delete_cookie("refresh_token")  # 남아 있는 refresh 쿠키도 삭제


# ▲▲▲ [팀원2] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원4] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원4] 작성 구역 끝 ▲▲▲

# ▼▼▼ [팀원5] 작성 구역 시작 (이 줄과 '끝' 줄 사이에만 붙여 넣기) ▼▼▼

# ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
