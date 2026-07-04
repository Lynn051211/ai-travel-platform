from sqlalchemy import Column, Integer, String, DateTime, func
from database import Base


class KnowledgeDoc(Base):
    __tablename__ = "knowledge_docs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(10), nullable=False)  # pdf, txt
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
