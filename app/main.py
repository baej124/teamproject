from fastapi import FastAPI

from app.apis.practice_apis import router as practice_router

app = FastAPI(title="Pneumonia Backoffice API", version="0.1.0")

# ---- [5일차 추가] User API 라우터 연결 ----
from app.apis.auth_apis import router as auth_router
from app.apis.user_apis import router as user_router
 
app.include_router(auth_router)
app.include_router(user_router)


app.include_router(practice_router)


@app.get("/")
def root():
    return {"message": "서버가 정상 동작 중입니다. /docs 에서 API를 확인하세요."}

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
