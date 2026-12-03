# =============================================================
# [팀원2] app/models/patient.py  →  patients 테이블
#  ERD:
#   id bigint [pk, increment]
#   name varchar(30) [not null]
#   age smallint [not null]
#   gender gender [null]
#   phone varchar(11) [not null]     -- 국내 전화번호로 한정
#   created_at datetime [not null, default: current_timestamp]
#   updated_at datetime
# =============================================================
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, func, Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.databases import Base
from app.models.enums import Gender


class Patient(Base):
    __tablename__ = "patients"

    # bigint [pk, increment]
    # SQLite 는 "INTEGER PRIMARY KEY" 일 때만 번호를 자동으로 붙여 줘요.
    # 그래서 SQLite 에서는 Integer, 다른 DB(PostgreSQL 등)에서는 BigInteger 로 만들어지게 해요.
    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)

    name: Mapped[str] = mapped_column(String(30), nullable=False, comment="환자 성명")

    # smallint : 작은 정수 (나이에 충분)
    age: Mapped[int] = mapped_column(SmallInteger, nullable=False, comment="환자 나이")

    # [null] : 빈 값 허용. users 와 같은 gender 타입을 함께 사용
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender, name="gender"), nullable=True, comment="환자 성별")

    # varchar(11) : 하이픈 없이 숫자 11자리 (예: 01012345678)
    phone: Mapped[str] = mapped_column(String(11), nullable=False, comment="환자 연락처 (국내 번호)")

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now(), comment="환자 정보 등록 일시")
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), comment="환자 정보 수정 일시")
