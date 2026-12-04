# =============================================================
# [팀장 · 공통] app/models/enums.py
#  ERD의 Enum 3개를 파이썬 Enum 으로 정의해요.
#  여러 테이블이 같이 쓰기 때문에(gender 는 users, patients 둘 다 사용)
#  한 파일에 모아 두고 각 모델에서 import 해서 씁니다.
# =============================================================

import enum


class Gender(str, enum.Enum):
    # 성별 (users, patients 공통)
    M = 'M'  # male
    F = 'F'  # female


class Role(str, enum.Enum):
    # 유저 권한 (users)
    PENDING = 'PENDING'  # 권한 부여 대기
    STAFF = 'STAFF'      # 폐렴 추적 관련 데이터 CRUD 허용
    ADMIN = 'ADMIN'      # 전체 데이터 CRUD 허용


class Department(str, enum.Enum):
    # 유저 부서 (users)
    MEDICAL = 'MEDICAL'    # 의료진
    DEV = 'DEV'            # 개발팀
    RESEARCH = 'RESEARCH'  # 연구진
