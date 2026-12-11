# 🩻 AI 흉부 X-ray 폐렴 진단 지원 백오피스 (4조)

병원 내부 직원이 **환자·진료기록을 관리**하고, 흉부 X-ray를 올리면 **AI가 폐렴 여부, 신뢰도(Confidence), Heatmap**을 보여 주는 백오피스 웹 서비스입니다.

- 기간: 2026.11.30 ~ 2026.12.15 (2주 해커톤)
- 팀: 4조 5명 (팀원1 팀장, 팀원2 ~ 팀원5)

---

## 목차

1. [기술 스택](#1-기술-스택)
2. [서비스 구조](#2-서비스-구조)
3. [실행 방법](#3-실행-방법)
4. [프로젝트 진행 단계 (Final Step)](#4-프로젝트-진행-단계-final-step)
5. [팀원 역할](#5-팀원-역할)
6. [API 목록](#6-api-목록)
7. [트러블슈팅과 회고](#7-트러블슈팅과-회고)
8. [개발 가이드: Alembic 마이그레이션](#8-개발-가이드-alembic-마이그레이션)

---

## 1. 기술 스택

| 구분 | 사용 기술 |
| --- | --- |
| 백엔드 | FastAPI (비동기), SQLAlchemy 2.0 async, Pydantic v2 |
| DB | SQLite (`ai_health.db`, aiosqlite) · Alembic 마이그레이션 |
| 인증 | JWT (access 30분 · refresh 7일 HttpOnly 쿠키), 비밀번호 Argon2 해시 |
| AI | PyTorch `SimpleCNN` (흑백 128×128), Grad-CAM Heatmap |
| 프론트엔드 | 운영진 제공 SPA 템플릿 (`static/`) |
| 환경·협업 | uv, Git · GitHub Flow, Docker (진행 중) |

## 2. 서비스 구조

```mermaid
flowchart LR
    B[브라우저<br/>static/ SPA] -- "fetch /api/v1/...<br/>Bearer 토큰" --> A[FastAPI<br/>app/main.py]
    A --> L[apis → services → repositories]
    L --> D[(SQLite<br/>ai_health.db)]
    A --> W[worker/<br/>SimpleCNN + Grad-CAM]
    W --> U[uploads/<br/>xray · heatmap]
```

| 폴더 | 역할 |
| --- | --- |
| `app/apis/` | 요청을 받고 응답을 돌려줌 (라우터) |
| `app/services/` | 업무 규칙 (중복 확인, 권한별 처리 등) |
| `app/repositories/` | DB 읽기·쓰기만 담당 |
| `app/schemas/` | 요청·응답 형식 검사 (Pydantic) |
| `app/models/` | DB 테이블 설계 (SQLAlchemy) |
| `app/core/` | 설정, DB 연결, 보안(JWT·해시), 권한 의존성, 파일 저장 |
| `worker/` | AI 예측 모델과 Heatmap |
| `static/` | 프론트엔드 화면 (`apis.js`에서 우리 API로 연결) |
| `scripts/` | 테스트 계정·데이터 생성, 모델 점검·평가 |
| `docs/` | 일차별 설계 문서와 실행 화면 |

### DB 테이블

| 테이블 | 역할 | 관계 |
| --- | --- | --- |
| `users` | 계정, 부서, 권한 | — |
| `patients` | 환자 기본 정보 | — |
| `medical_records` | 차트번호, 증상 | `patient_id` → patients (CASCADE) |
| `xray_images` | X-ray 경로, 촬영 일시 | `record_id` → medical_records (CASCADE), `uploader_id` → users (SET NULL) |
| `ai_analysis_results` | 폐렴 여부, 신뢰도, Heatmap, 모델명 | `record_id` → medical_records (CASCADE) |

## 3. 실행 방법

> 작업 전에는 항상 **최신 main 받기**부터 해 주세요.

| 단계 | Windows (PowerShell) | macOS (터미널) |
| --- | --- | --- |
| 최신 받기 | `git switch main` → `git pull origin main --no-edit` | 같음 |
| 패키지 설치 | `py -m uv sync` | `uv sync` |
| 가상환경 켜기 | `.venv\Scripts\activate` | `source .venv/bin/activate` |
| 설정 파일 | `.env.example`을 복사해 `.env` 만들기 | 같음 |
| DB 만들기 | `alembic upgrade head` | 같음 |
| 테스트 데이터 | `python scripts/make_test_users.py` → `python scripts/make_test_data.py` | 같음 |
| 서버 실행 | `fastapi run app/main.py` | 같음 |

- 화면: <http://127.0.0.1:8000/>
- API 문서 (Swagger): <http://127.0.0.1:8000/docs>
- `.env`에 `JWT_SECRET_KEY`를 32바이트 이상 랜덤 값으로 넣어 주세요. (`python -c "import secrets; print(secrets.token_hex(32))"`)
- 테스트 계정 (**로컬 전용**, 비밀번호 `test1234!`): `admin@test.com`(ADMIN), `staff@test.com`(STAFF·의료진), `researcher@test.com`(STAFF·연구진), `pending@test.com`(대기자)

> `.env`, `ai_health.db`, `uploads/`, 데이터셋은 커밋하지 않습니다.

## 4. 프로젝트 진행 단계 (Final Step)

| # | 단계 | 우리 팀이 한 일 | 시기 | 상태 |
| --- | --- | --- | --- | --- |
| 1 | Team Rule 정의 | `team_rules.md` + 작업 규칙(0단계 최신화, 작성 구역, 파일명 지정 `git add`) | 1일차 | ✅ |
| 2 | 사용자 요구사항 정의 | 요구사항 정의서를 읽고 요구사항 ID를 API와 1:1로 연결 | 5~7일차 | ✅ |
| 3 | API 명세서 작성 | 일차별 API 설계 문서 (20개 API, 담당자별 구역) | 5~7일차 | ✅ |
| 4 | Git & GitHub Branch 전략 | GitHub Flow, 브랜치 이름 규칙, PR 리뷰 후 Merge | 2일차 | ✅ |
| 5 | 프로젝트 세팅 | 템플릿 분석, uv, `.env`, SQLite, 모델 5개 + Alembic | 3~4일차 | ✅ |
| 6 | API·AI 워커 코드 + 병합 | 작성 구역 분담 → 각자 PR → 리뷰 → Merge | 5~8일차 | ✅ |
| 7 | 아키텍처 설계 및 적용 | 레이어드 아키텍처, 의존성 주입, AI 워커 분리, SPA + API 서버 | 3·8일차 | ✅ |
| 8 | 도커 인프라 파일 | `app/Dockerfile`, `.dockerignore`, `docker-compose.yml` | 마지막 날 | 🔄 진행 중 |
| 9 | AWS 배포 | 파이널 프로젝트에서 진행 예정 | — | ⏳ |
| 10 | QA 진행 | Swagger 테스트, 앱 실행 화면 23개 확인, 버그 수정 PR | 5~8일차 이후 | ✅ |

### 1. Team Rule 정의
- 서로 응원하기, 막히면 같이 해결하기, 마이크로 대화하기, 물어보면 대답하기 ([team_rules.md](team_rules.md))
- 작업 규칙: **작업 전 최신 main 받기**, 자기 작성 구역 밖은 수정하지 않기, `git add .` 대신 파일 이름 지정, 비밀 정보 커밋 금지

### 2. 사용자 요구사항 정의
- 사용자 REQ-USER-001~009, 환자 REQ-PTNT-001~005, 진료기록 REQ-MDR-001~003, AI 예측 REQ-PRED-001~002
- 비기능: 모든 API 3초 이내, 토큰 정책(NFR-USER-001), 모델 Recall ≥ 0.90(NFR-PRED-001)

### 3. API 명세서 작성
- 공통 규칙: `/api/v1/...`, 오류 `{"detail": "..."}`, 201 생성 · 204 삭제 · 401 인증 실패 · 403 권한 없음 · 404 없음 · 409 중복 · 422 형식 오류
- 같은 양식으로 작성: 개요(요구사항 ID, 엔드포인트, 메서드, 인증) → 요청 → 응답 → 비고
- 문서: [5일차 User](docs/5일차_USER_API_설계.md) · [6일차 환자·진료기록](docs/6일차_환자관리_API_설계.md) · [7일차 AI 예측](docs/7일차_폐렴예측_API_설계.md)

### 4. Git & GitHub Branch 전략
- 5명·2주 단기 프로젝트라 **GitHub Flow** 선택 (`main` + 작업 브랜치)
- 브랜치 이름: `feature/*`, `fix/*`, `docs/*`, `exp/*` (예: `feature/prediction-run`, `fix/day8-utils-root`)
- 흐름: 최신 main 받기 → 브랜치 → 커밋 → push → PR → 리뷰 → Merge → 브랜치 삭제
- 문서: [2일차 브랜치 전략](docs/2일차_git_branch_전략.md)

### 5. 프로젝트 세팅
- 템플릿 폴더별 역할 분석: [3일차 프로젝트 뜯어보기](docs/3일차_프로젝트_뜯어보기.md)
- uv(`pyproject.toml` + `uv.lock`)로 모두 같은 환경, `.env`로 설정 분리
- 각자 바로 실행할 수 있게 MySQL 대신 SQLite 사용, Alembic으로 테이블 생성: [4일차 DB 마이그레이션](docs/4일차_db_migration.md)
- ERD의 `xray_images.uploader_id`(NOT NULL + set null 모순)를 **NULL 허용 + SET NULL**로 결정 → 회원 탈퇴(즉시 삭제)와 환자 X-ray 보존을 둘 다 만족

### 6. API·AI 워커 코드 작성 + 브랜치 병합
- 파일마다 `▼▼▼ [팀원N] 작성 구역` 을 나눠 같은 파일을 동시에 수정해도 충돌이 거의 없게 함
- 팀장이 공통 코드·뼈대를 먼저 병합 → 각자 구역을 채워 PR → 리뷰 → Merge → 팀장 Swagger 최종 점검

### 7. 아키텍처 설계 및 적용
| 설계 | 내용 |
| --- | --- |
| 레이어드 아키텍처 | apis → services → repositories → models (+ schemas, core) |
| 의존성 주입 | `get_current_user` → `require_approved` → `require_medical` / `require_admin` |
| AI 워커 분리 | `worker/model.py`(예측), `worker/heatmap.py`(Grad-CAM) |
| 성능 | 서버 시작 시 모델 1회 로딩(`lru_cache`), 예측은 `run_in_threadpool`, 같은 모델 결과 재사용 |
| 프론트엔드 연결 | `/static` 제공, 화면 주소는 `index.html`로(새로고침 404 방지), `apis.js`에서 값 변환 |

### 8. 도커 인프라 파일 (진행 중)
- `app/Dockerfile`: FastAPI 이미지 빌드·실행
- `app/.dockerignore`: `.env`, 파이썬·라이브러리 캐시, 도커 설정, `docs`, `README.md`, IDE 설정 제외
- `docker-compose.yml`: `fastapi`(로컬 코드 `/app` 마운트, `--reload`) + `mysql` 서비스

### 9. AWS 배포
- 이번 기간에는 진행하지 않았고, 파이널 프로젝트에서 도커 이미지 → 서버 실행 → DB 분리 → 환경변수·비밀키 관리 순서로 진행 예정

### 10. QA 진행
- 5~7일차: Swagger로 API별 성공·실패 케이스 테스트 (테스트 계정·데이터 스크립트 활용)
- 8일차: 실제 화면에서 23개 화면 동작 + F12 Network로 요청·응답 확인 → [8일차 앱 실행 화면](docs/8일차_앱_실행화면.md)
- 이후: 회원 탈퇴 후 로그아웃 오류 수정, 누락된 프론트 코드 반영 등 버그 수정 PR

## 5. 팀원 역할

| 팀원 | User API | 환자·진료기록 API | AI 예측 | 그 밖에 |
| --- | --- | --- | --- | --- |
| **팀원1 (팀장)** | 로그인 | 환자 등록 | 모델 연결 (`worker/model.py`) | 공통 코드·뼈대 (`app/core`), 브랜치 전략, 테스트 스크립트, 프론트엔드 연결 |
| **팀원2** | 회원가입, 마이페이지, 회원 탈퇴 | 환자 목록·검색, 환자 상세 | 예측 결과 목록 | 설정·DB 연결 문서, 로그아웃 오류 발견·수정 |
| **팀원3** | 토큰 재발급, 로그아웃 | 환자 수정, 환자 삭제 | AI 폐렴 예측 (결과 재사용) | 모델·ORM 문서, `ai_analysis_results` 모델 |
| **팀원4** | 회원 정보 수정, 비밀번호 변경 | 진료기록 목록, 진료기록 상세 | Heatmap (Grad-CAM) | 스키마·Alembic 문서, `xray_images` 모델 (SET NULL 결정) |
| **팀원5** | 회원 목록, 권한 변경 (ADMIN) | 진료기록 등록 (X-ray 업로드) | 모델 평가 (`scripts/evaluate_model.py`) | 레이어·API 흐름 문서, `medical_records` 모델 |

## 6. API 목록

| # | 기능 | Method | Endpoint | 권한 | 담당 |
| --- | --- | --- | --- | --- | --- |
| 1 | 로그인 | `POST` | `/api/v1/auth/login` | 없음 | 팀원1 |
| 2 | 회원가입 | `POST` | `/api/v1/users/signup` | 없음 | 팀원2 |
| 3 | 마이페이지 조회 | `GET` | `/api/v1/users/me` | 로그인 | 팀원2 |
| 4 | 회원 탈퇴 | `DELETE` | `/api/v1/users/me` | 로그인 | 팀원2 |
| 5 | access 토큰 재발급 | `POST` | `/api/v1/auth/token/refresh` | refresh 쿠키 | 팀원3 |
| 6 | 로그아웃 | `POST` | `/api/v1/auth/logout` | 로그인 | 팀원3 |
| 7 | 회원 정보 수정 | `PATCH` | `/api/v1/users/me` | 로그인 | 팀원4 |
| 8 | 비밀번호 변경 | `PATCH` | `/api/v1/users/me/password` | 로그인 | 팀원4 |
| 9 | 회원 목록 조회 | `GET` | `/api/v1/users` | ADMIN | 팀원5 |
| 10 | 회원 권한 변경 | `PATCH` | `/api/v1/users/{user_id}/role` | ADMIN | 팀원5 |
| 11 | 환자 등록 | `POST` | `/api/v1/patients` | 의료진·ADMIN | 팀원1 |
| 12 | 환자 목록 조회 | `GET` | `/api/v1/patients` | 승인된 사용자 | 팀원2 |
| 13 | 환자 상세 조회 | `GET` | `/api/v1/patients/{patient_id}` | 승인된 사용자 | 팀원2 |
| 14 | 환자 정보 수정 | `PATCH` | `/api/v1/patients/{patient_id}` | 승인된 사용자 | 팀원3 |
| 15 | 환자 삭제 | `DELETE` | `/api/v1/patients/{patient_id}` | 승인된 사용자 | 팀원3 |
| 16 | 진료기록 목록 조회 | `GET` | `/api/v1/patients/{patient_id}/medical-records` | 승인된 사용자 | 팀원4 |
| 17 | 진료기록 상세 조회 | `GET` | `/api/v1/medical-records/{record_id}` | 승인된 사용자 | 팀원4 |
| 18 | 진료기록 등록 | `POST` | `/api/v1/patients/{patient_id}/medical-records` | 의료진·ADMIN | 팀원5 |
| 19 | AI 폐렴 예측 | `POST` | `/api/v1/medical-records/{record_id}/predictions` | 승인된 사용자 | 팀원3 |
| 20 | AI 예측 결과 목록 | `GET` | `/api/v1/medical-records/{record_id}/predictions` | 승인된 사용자 | 팀원2 |

- 승인된 사용자: STAFF 또는 ADMIN (대기자 PENDING은 403)
- AI 예측은 새로 예측하면 **201**, 같은 모델로 이미 예측한 결과가 있으면 다시 계산하지 않고 **200 + `cached: true`**

## 7. 트러블슈팅과 회고

| 문제 | 원인 | 해결 / 배운 점 |
| --- | --- | --- |
| pull·merge 충돌로 시간 지연 | 작업 전에 최신 main을 받지 않음 | 모든 작업을 `git pull origin main --no-edit`로 시작 |
| `.venv` 커밋, `uv.lock` 충돌 | `.gitignore` 누락, `git add .` 사용 | `.gitignore` 정비, 파일 이름 지정 커밋, `uv lock` 재생성 |
| ERD `uploader_id` 모순 | NOT NULL + set null | NULL 허용 + SET NULL로 탈퇴와 자료 보존을 함께 만족 |
| 화면 시간이 9시간 차이 | SQLite가 UTC를 시간대 없이 저장 | 프론트에서 UTC로 해석해 한국 시간으로 표시 |
| 탈퇴 후 로그아웃이 안 되고 '로딩 중' 지속 | 로그아웃 401 → 재발급 → 로그아웃 반복, 프론트 함수 누락 | 로그아웃을 재발급 대상에서 제외, `finally`로 상태 정리, 누락 파일 반영 |

**회고**
- 작성 구역으로 일을 나누니 5명이 같은 파일을 동시에 작업해도 충돌이 거의 없었다.
- API 명세를 먼저 정하고 코드를 쓰니 담당이 명확했지만, 템플릿과 명세가 달라 연결 작업이 필요했다. 파이널에서는 **프론트·백엔드 명세를 처음부터 함께 확정**한다.
- 해커톤 데이터에 정답 라벨이 없어 모델 성능(Recall ≥ 0.90)은 라벨 있는 데이터로 다시 검증해야 한다.

**남은 과제**: 토큰 재발급 라우트 중복 정리, 환자 삭제 시 Heatmap 파일 정리, 라벨 데이터로 모델 평가, `main` 브랜치 보호 규칙, Docker 실행 확인, AWS 배포

---

## 8. 개발 가이드: Alembic 마이그레이션

이 프로젝트는 데이터베이스 마이그레이션을 위해 Alembic을 사용합니다.

### 1. 마이그레이션 파일 생성 (자동 생성)
모델(`app/models/`)이 변경된 경우 다음 명령어를 실행하여 마이그레이션 파일을 생성합니다.
```bash
uv run alembic revision --autogenerate -m "변경 내용 설명"
```

### 2. 데이터베이스에 반영
생성된 마이그레이션을 데이터베이스에 적용하려면 다음 명령어를 실행합니다.
```bash
uv run alembic upgrade head
```

### 3. 이전 상태로 되돌리기 (Rollback)
마지막 마이그레이션을 취소하려면 다음 명령어를 실행합니다.
```bash
uv run alembic downgrade -1
```
