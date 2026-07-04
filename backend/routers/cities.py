from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.city import City
from schemas.common import CityCreate, CityResponse
from routers.auth import require_admin, require_auth

router = APIRouter(prefix="/api/cities", tags=["cities"])


@router.get("/", response_model=list[CityResponse])
def list_cities(db: Session = Depends(get_db)):
    return db.query(City).order_by(City.id).all()


@router.post("/", response_model=CityResponse)
def create_city(data: CityCreate, db: Session = Depends(get_db), _=Depends(require_admin)):
    if db.query(City).filter(City.name == data.name).first():
        raise HTTPException(status_code=400, detail="城市已存在")
    city = City(**data.model_dump())
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


@router.put("/{city_id}")
def update_city(city_id: int, data: dict, db: Session = Depends(get_db), _=Depends(require_admin)):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="城市不存在")
    for field in ["name", "country", "province", "description", "image_url", "region", "subregion", "lat", "lng"]:
        if field in data:
            setattr(city, field, data[field])
    db.commit()
    db.refresh(city)
    return city


@router.delete("/{city_id}")
def delete_city(city_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="城市不存在")
    from models.attraction import Attraction
    from models.restaurant import Restaurant
    db.query(Attraction).filter(Attraction.city_id == city_id).delete()
    db.query(Restaurant).filter(Restaurant.city_id == city_id).delete()
    db.delete(city)
    db.commit()
    return {"message": "已删除"}
