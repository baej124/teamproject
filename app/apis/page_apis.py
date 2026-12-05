# =============================================================
# app/apis/page_apis.py  →  화면(HTML) 주소 모음
#  - 브라우저에서 /login, /home 같은 주소를 열면 HTML 파일을 보내 줘요.
#  - 화면 속 버튼은 자바스크립트로 /api/v1/... (오늘 만든 API)를 불러요.
#  - include_in_schema=False: Swagger 목록에는 안 보이게 (API가 아니라 화면이라서)
# =============================================================
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

# 이 파일 위치 기준으로 app/static 폴더를 찾아요 (서버를 어느 폴더에서 켜도 동작)
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
PAGES_DIR = STATIC_DIR / "pages"

router = APIRouter(include_in_schema=False)


def page(file_name: str) -> FileResponse:
    return FileResponse(PAGES_DIR / file_name)


@router.get("/login")
async def login_page():
    return page("login.html")


@router.get("/signup")
async def signup_page():
    return page("signup.html")


@router.get("/home")
async def home_page():
    return page("home.html")


@router.get("/my-page")
async def my_page():
    return page("my_page.html")


@router.get("/admin/users")
async def admin_users_page():
    return page("admin_users.html")


@router.get("/patients")
async def patients_page():
    return page("patients.html")
