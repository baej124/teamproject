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
