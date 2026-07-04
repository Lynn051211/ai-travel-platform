from sqlalchemy import Column, Integer, String, Float, DateTime, func
from database import Base


class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    country = Column(String(50), nullable=False, default="中国")
    province = Column(String(50), nullable=False, default="")
    region = Column(String(50), default="亚洲")
    subregion = Column(String(50), default="东亚")
    description = Column(String(500), default="")
    image_url = Column(String(500), default="")
    lat = Column(Float, default=0.0)
    lng = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
