from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Integer, String, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.databases import Base
from app.models.enums import Department, Gender, Role


class User(Base):
    __tablename__ = 'users'

    # integer [pk, increment] : 기본키, 자동 증가
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # [unique] : 같은 이메일 중복 불가
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    # 비밀번호는 해시값만 저장 (평문 저장 X)
    hashed_password: Mapped[str | None] = mapped_column(String(255), comment='해시된 비밀번호 (평문 저장 X)')
    name: Mapped[str | None] = mapped_column(String(20))
    phone_number: Mapped[str | None] = mapped_column(String(20), unique=True, comment='유저 휴대폰 번호')
    gender: Mapped[Gender] = mapped_column(Enum(Gender, name='gender'), nullable=False, comment='성별')
    department: Mapped[Department] = mapped_column(Enum(Department, name='department'), nullable=False, comment='부서')
    role: Mapped[Role] = mapped_column(Enum(Role, name='role'), nullable=False, comment='부여된 역할 권한')
    # default: true
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=true(), comment='계정 활성화 여부')
    # default: current_timestamp
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now(), comment='유저 생성 일시')
    # 수정될 때 현재 시각으로 바뀜
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now(), comment='유저 정보 수정 일시')
