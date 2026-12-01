from fastapi import FastAPI

from app.apis.practice_apis import router as practice_router

app = FastAPI(title="Pneumonia Backoffice API", version="0.1.0")

# practice_apis.py 의 라우터를 앱에 추가
app.include_router(practice_router)


@app.get("/")
def root():
    return {"message": "서버가 정상 동작 중입니다. /docs 에서 API를 확인하세요."}
