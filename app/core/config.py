from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_USER: str = "root"
    DB_PASSWORD: str = "password1234"
    DB_HOST: str = "localhost"
    DB_PORT: str = "3306"
    DB_NAME: str = "ai_health"
    DATABASE_URL: str | None = None

    # ---- [5일차 추가] JWT / 쿠키 설정 (값은 .env 에서 바꿀 수 있어요) ----
    JWT_SECRET_KEY: str = "change-me-in-env"        # 반드시 .env 에서 긴 랜덤 문자열로 바꾸기
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30           # access 토큰 30분
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7              # refresh 토큰 7일
    COOKIE_SECURE: bool = False                     # 로컬(http) 테스트는 False, 배포(https)는 True

    # ---- [6일차 추가] X-ray 이미지 업로드 설정 ----
    UPLOAD_DIR: str = "uploads"                     # 이미지 저장 폴더 (프로젝트 폴더 기준)
    MAX_UPLOAD_SIZE_MB: int = 10                    # 이미지 최대 크기 (MB)


    model_config = {
        "env_file": ".env",
        "extra": "ignore"
    }


settings = Settings()