from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func
from database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    city_id = Column(Integer, ForeignKey("cities.id"), nullable=False)
    cuisine = Column(String(50), default="")
    description = Column(String(500), default="")
    image_url = Column(String(500), default="")
    address = Column(String(300), default="")
    rating = Column(Float, default=4.0)
    avg_price = Column(String(30), default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
