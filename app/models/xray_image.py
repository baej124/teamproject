# =============================================================
# [팀원4] app/models/xray_image.py  →  xray_images 테이블
#  ERD:
#   id bigint [pk, increment]
#   record_id bigint [not null]       -- medical_records.id FK
#   uploader_id bigint [not null]     -- users.id FK (업로드한 유저)
#   image_url varchar(2048) [not null]
#   shooting_datetime datetime [not null]   -- X-ray 촬영 일시
#   created_at datetime [not null, default: current_timestamp]
#  관계: record_id > medical_records.id [delete: cascade]
#        uploader_id > users.id [delete: set null]
#
#  ※ ERD 확인 필요: uploader_id 는 [not null] 인데 삭제 규칙이 [set null] 이에요.
#    유저를 지우면 NULL 을 넣어야 하는데 NOT NULL 이면 삭제가 실패해요.
#    그래서 set null 이 동작하도록 nullable=True 로 작성했어요. (팀에서 최종 결정)
# =============================================================
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, func, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.databases import Base


class XrayImage(Base):
    __tablename__ = "xray_images"

    # bigint [pk, increment]
    # SQLite 는 "INTEGER PRIMARY KEY" 일 때만 번호를 자동으로 붙여 줘요.
    # 그래서 SQLite 에서는 Integer, 다른 DB(PostgreSQL 등)에서는 BigInteger 로 만들어지게 해요.
    id: Mapped[int] = mapped_column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)

    # 진료기록이 지워지면 X-ray 이미지 기록도 같이 삭제
    record_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("medical_records.id", ondelete="CASCADE"), nullable=False, comment="진료 기록 id"
    )

    # 업로드한 유저가 지워져도 이미지 기록은 남기고, uploader_id 만 비움(NULL)
    uploader_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="업로드한 유저 id"
    )

    # varchar(2048) : 긴 URL 도 저장할 수 있게 넉넉하게
    image_url: Mapped[str] = mapped_column(String(2048), nullable=False, comment="이미지 url")

    shooting_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="X-ray 촬영 일시")

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now(), comment="X-ray 이미지 등록 일시")