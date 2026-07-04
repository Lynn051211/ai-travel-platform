from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func
from database import Base


class Attraction(Base):
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=False)
    description = Column(String(2000), default="")
    image_url = Column(String(500), default="")
    address = Column(String(300), default="")
    lat = Column(Float, default=0.0)
    lng = Column(Float, default=0.0)
    rating = Column(Float, default=4.0)
    price = Column(String(50), default="免费")
    open_time = Column(String(100), default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
