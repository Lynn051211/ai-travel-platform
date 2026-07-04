from sqlalchemy import Column, Integer, String, Enum, DateTime, Boolean, func
from database import Base
import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    user = "user"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(20), nullable=False, index=True)
    phone = Column(String(200), unique=True, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)  # 7-day cooling-off
    hashed_password = Column(String(128), nullable=False)
    nickname = Column(String(50), default="")
    avatar_url = Column(String(255), default="")
    role = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    is_banned = Column(Boolean, default=False)
    ban_until = Column(DateTime(timezone=True), nullable=True)
    last_read_notif_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
