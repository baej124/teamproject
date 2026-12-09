from fastapi import FastAPI

from app.apis.practice_apis import router as practice_router

app = FastAPI(title="Pneumonia Backoffice API", version="0.1.0")

# ---- [5일차 추가] User API 라우터 연결 ----
from app.apis.auth_apis import router as auth_router
from app.apis.user_apis import router as user_router
 
app.include_router(auth_router)
app.include_router(user_router)


app.include_router(practice_router)


# [8일차] "/" 는 이제 프론트엔드 화면(static/index.html)을 보여 줘요 → 파일 맨 아래 SPA 주소 참고

# ---- [6일차 추가] app/main.py 맨 아래에 붙여 넣기 (app = FastAPI(...) 보다 아래) ----
from fastapi.staticfiles import StaticFiles
 
from app.apis.medical_record_apis import router as medical_record_router
from app.apis.patient_apis import router as patient_router
from app.core.files import UPLOAD_ROOT, ensure_upload_dirs
 
ensure_upload_dirs()                                                    # uploads/xray 폴더 만들기
app.mount("/uploads", StaticFiles(directory=UPLOAD_ROOT), name="uploads")   # 저장한 이미지를 주소로 열 수 있게
app.include_router(patient_router)
app.include_router(medical_record_router)

# ---- [7일차 추가] app/main.py 맨 아래에 붙여 넣기 ----
from app.apis.prediction_apis import router as prediction_router
from worker.model import get_predictor
 
get_predictor()                          # 서버가 켜질 때 모델을 메모리에 올려 두기 (첫 요청도 빠르게, 3초 이내)
app.include_router(prediction_router)

# ---- [8일차 추가] 프론트엔드 템플릿(static) 연결: 반드시 파일 맨 아래에 두기 ----
from pathlib import Path

from fastapi import HTTPException
from fastapi.responses import FileResponse

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"     # 프로젝트 폴더의 static
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")   # js, css, templates


@app.get("/{full_path:path}", include_in_schema=False)
async def frontend(full_path: str):
    """화면 주소(/, /login, /patients/3 ...)는 모두 index.html 을 돌려주고, 화면 이동은 app.js 가 처리해요.
    새로고침해도 404 가 나지 않게 하는 장치예요. API·문서·파일 주소는 여기서 다루지 않아요."""
    if full_path.startswith(("api/", "docs", "redoc", "openapi.json", "static/", "uploads/")):
        raise HTTPException(status_code=404, detail="Not Found")
    return FileResponse(STATIC_DIR / "index.html")
