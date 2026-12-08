# =============================================================
# [팀장 · 공통] app/core/files.py  →  X-ray 이미지 파일 저장·삭제
#  - 요구사항(REQ-MDR-001): 이미지는 서버가 실행되는 컴퓨터의 로컬 폴더에 저장
#  - 저장 위치: 프로젝트 폴더/uploads/xray/랜덤이름.png
#  - DB 에는 파일 자체가 아니라 주소(image_url)만 저장: /uploads/xray/랜덤이름.png
# =============================================================
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

UPLOAD_ROOT = Path(settings.UPLOAD_DIR)          # 기본값 "uploads" (서버를 켠 폴더 기준)
XRAY_DIR = UPLOAD_ROOT / "xray"
URL_PREFIX = "/uploads"                          # main.py 에서 이 주소로 폴더를 열어 줘요
ALLOWED_TYPES = {"image/png": ".png", "image/jpeg": ".jpg"}


def ensure_upload_dirs() -> None:
    """uploads/xray 폴더가 없으면 만들기 (서버 시작할 때 한 번)"""
    XRAY_DIR.mkdir(parents=True, exist_ok=True)


async def save_xray_image(file: UploadFile) -> str:
    """업로드된 X-ray 이미지를 저장하고 접근 주소(image_url)를 돌려줌"""
    ext = ALLOWED_TYPES.get(file.content_type or "")
    if ext is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-ray 이미지는 PNG 또는 JPG 파일만 올릴 수 있습니다.")
    data = await file.read()
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "빈 파일입니다.")
    if len(data) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"이미지는 {settings.MAX_UPLOAD_SIZE_MB}MB 이하만 올릴 수 있습니다.")
    ensure_upload_dirs()
    file_name = f"{uuid.uuid4().hex}{ext}"       # 같은 이름 파일이 겹치지 않게 랜덤 이름
    (XRAY_DIR / file_name).write_bytes(data)
    return f"{URL_PREFIX}/xray/{file_name}"


def delete_upload_file(image_url: str) -> None:
    """image_url 에 해당하는 파일을 지움 (uploads 폴더 밖 파일은 절대 지우지 않음)"""
    if not image_url or not image_url.startswith(URL_PREFIX + "/"):
        return
    path = (UPLOAD_ROOT / image_url[len(URL_PREFIX) + 1:]).resolve()
    if UPLOAD_ROOT.resolve() in path.parents and path.is_file():
        path.unlink()

# ---- [7일차 추가] app/core/files.py 맨 아래에 붙여 넣기 ----
HEATMAP_DIR = UPLOAD_ROOT / "heatmap"
 
 
def url_to_path(image_url: str) -> Path | None:
    """/uploads/... 주소 → 실제 파일 경로 (uploads 폴더 밖이면 None)"""
    if not image_url or not image_url.startswith(URL_PREFIX + "/"):
        return None
    path = (UPLOAD_ROOT / image_url[len(URL_PREFIX) + 1:]).resolve()
    if UPLOAD_ROOT.resolve() not in path.parents:
        return None
    return path
 
 
def save_heatmap_image(image) -> str:
    """Heatmap 그림(PIL 이미지)을 uploads/heatmap/ 에 저장하고 주소를 돌려줌"""
    HEATMAP_DIR.mkdir(parents=True, exist_ok=True)
    file_name = f"{uuid.uuid4().hex}.png"
    image.save(HEATMAP_DIR / file_name, "PNG")
    return f"{URL_PREFIX}/heatmap/{file_name}"
