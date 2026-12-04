# =============================================================
# [팀원3] app/models/ai_analysis_result.py  →  ai_analysis_results 테이블
#  ERD:
#   id bigint [pk, increment]
#   record_id bigint [not null]            -- medical_records.id FK
#   is_pneumonia bool [not null]           -- 폐렴 진단 여부
#   confidence decimal(5, 2) [not null]    -- AI 예측 신뢰도
#   heatmap_url varchar(255) [not null]    -- 병변 표시 이미지 url
#   ai_model varchar(50) [not null]        -- 사용한 모델명/모델 파일
#   created_at datetime [not null, default: current_timestamp]
#   updated_at datetime
#  관계: record_id > medical_records.id [delete: cascade]
# =============================================================
from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.databases import Base


class AiAnalysisResult(Base):
    __tablename__ = "ai_analysis_results"

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )

    record_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("medical_records.id", ondelete="CASCADE"),
        nullable=False,
        comment="진료 기록 id",
    )

    is_pneumonia: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        comment="폐렴 진단 여부",
    )

    confidence: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        comment="AI 예측 신뢰도",
    )

    heatmap_url: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="병변 표시 이미지 url",
    )

    ai_model: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="AI 예측에 사용된 모델명/모델 파일",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        comment="AI 예측 결과 생성 일시",
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        onupdate=func.now(),
        comment="수정 일시",
    )
