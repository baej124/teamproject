#=============================================================
# [팀원5] app/models/medical_record.py  →  medical_records 테이블
#  ERD:
#   id bigint [pk, increment]
#   patient_id bigint [not null]          -- patients.id FK
#   chart_number varchar(50) [not null, unique]
#   symptoms text [not null]
#   created_at datetime [not null, default: current_timestamp]
#   updated_at datetime
#  관계: medical_records.patient_id > patients.id [delete: cascade]
#        (환자가 삭제되면 그 환자의 진료기록도 함께 삭제)
# =============================================================
from datetime import datetime
 
from sqlalchemy import BigInteger, DateTime, ForeignKey, func, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
 
from app.core.db.databases import Base
 
 
class MedicalRecord(Base):
    __tablename__ = "medical_records"
 
    # bigint [pk, increment]
    # SQLite 는 "INTEGER PRIMARY KEY" 일 때만 번호를 자동으로 붙여 줘요.
    # 그래서 SQLite 에서는 Integer, 다른 DB(PostgreSQL 등)에서는 BigInteger 로 만들어지게 해요.
    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
 
    # ForeignKey("테이블명.컬럼명") : 다른 테이블의 행을 가리키는 외래키
    # ondelete="CASCADE" : 가리키는 환자가 지워지면 이 행도 같이 지워짐
    patient_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, comment="환자 정보 테이블 FK"
    )
 
    chart_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, comment="환자 진료 차트 번호")
 
    # text : 길이 제한 없는 긴 글
    symptoms: Mapped[str] = mapped_column(Text, nullable=False, comment="환자 증상 기록")
 
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now(), comment="진료 정보 등록 일시")
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), comment="진료 정보 수정 일시")
