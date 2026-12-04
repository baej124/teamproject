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

# ▲▲▲ [팀원5] 작성 구역 끝 ▲▲▲
