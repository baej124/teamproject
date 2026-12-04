4일차 - DB Migration
1. DB 마이그레이션
SQLAlchemy로 정의한 모델을 Alembic을 통해 실제 데이터베이스에 반영한다.
이번 프로젝트는 SQLite를 사용하여 환자 정보, 진료 기록, X-ray 이미지 및 AI 분석 결과를 관리하는 구조로 구성되어 있다.
2. 마이그레이션 결과 (ERD)
![데이터베이스 ERD](./ai_health.png)
테이블	역할
`users`	사용자 계정, 소속 부서 및 권한 관리
`patients`	환자의 기본 인적 정보 관리
`medical_records`	환자의 진료 기록, 차트 번호 및 증상 관리
`xray_images`	X-ray 이미지 경로, 촬영 일시 및 업로드 사용자 정보 관리
`ai_analysis_results`	폐렴 예측 결과, 신뢰도, 히트맵 경로 및 AI 모델 정보 관리
`alembic_version`	현재 DB에 적용된 Alembic 마이그레이션 버전 관리
3. 테이블 간 관계
외래 키 (FK)	참조 대상 (PK)	설명
`medical_records.patient_id`	`patients.id`	진료 기록과 환자 연결
`xray_images.record_id`	`medical_records.id`	X-ray 이미지와 진료 기록 연결
`xray_images.uploader_id`	`users.id`	X-ray 이미지를 업로드한 사용자 연결
`ai_analysis_results.record_id`	`medical_records.id`	AI 분석 결과와 진료 기록 연결
환자 정보를 기준으로 진료 기록을 관리하고, 각 진료 기록에 X-ray 이미지와 AI 분석 결과를 연결하는 구조이다.
4. 마이그레이션 명령어
```bash
# 현재 DB 마이그레이션 버전 확인
uv run alembic current

# 기존 마이그레이션을 최신 버전까지 적용
uv run alembic upgrade head

# 적용된 버전 다시 확인
uv run alembic current
```
5. 결과
ERD에서 총 6개의 테이블(서비스용 5개, 마이그레이션 관리용 1개)과 4개의 외래 키 관계를 확인하였다. 이를 통해 환자, 진료 기록, X-ray 이미지 및 AI 분석 결과가 서로 연결되는 데이터베이스 구조를 확인할 수 있다.