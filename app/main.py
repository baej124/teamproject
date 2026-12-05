from fastapi import FastAPI
from fastapi.responses import FileResponse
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

from fastapi.staticfiles import StaticFiles

from app.apis.page_apis import STATIC_DIR
from app.apis.page_apis import router as page_router

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(page_router)