from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, func
from database import Base


class TravelNote(Base):
    __tablename__ = "travel_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    city = Column(String(50), default="")
    image_urls = Column(Text, default="[]")  # JSON array
    video_urls = Column(Text, default="[]")  # JSON array for video files
    rating = Column(Integer, default=0)  # 1-5 star rating
    likes_count = Column(Integer, default=0)
    status = Column(String(20), default="published")  # draft / published
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class NoteComment(Base):
    __tablename__ = "note_comments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, ForeignKey("travel_notes.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("note_comments.id"), nullable=True)
    reply_to_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    content = Column(String(500), nullable=False)
    image_urls = Column(Text, default="[]")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class NoteLike(Base):
    __tablename__ = "note_likes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    note_id = Column(Integer, ForeignKey("travel_notes.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
