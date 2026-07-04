import json, os, uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.attraction import Attraction
from models.restaurant import Restaurant
from models.travel_note import TravelNote, NoteComment, NoteLike
from models.favorite import Favorite
from schemas.common import (
    AttractionResponse, RestaurantResponse,
    TravelNoteResponse, TravelNoteCreate, TravelNoteUpdate,
    CommentCreate, CommentResponse, FavoriteResponse,
)
from routers.auth import require_auth, require_admin

router = APIRouter(prefix="/api", tags=["content"])

# ══════════════════════════════════════════════════════════════════════
# Attractions
# ══════════════════════════════════════════════════════════════════════

@router.get("/attractions", response_model=list[AttractionResponse])
def list_attractions(city_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Attraction)
    if city_id:
        q = q.filter(Attraction.city_id == city_id)
    return q.order_by(Attraction.rating.desc()).all()


@router.post("/attractions")
def create_attraction(data: dict, db: Session = Depends(get_db), _=Depends(require_admin)):
    attr = Attraction(**data)
    db.add(attr)
    db.commit()
    db.refresh(attr)
    return attr


@router.put("/attractions/{id}")
def update_attraction(id: int, data: dict, db: Session = Depends(get_db), _=Depends(require_admin)):
    attr = db.query(Attraction).filter(Attraction.id == id).first()
    if not attr:
        raise HTTPException(status_code=404, detail="景点不存在")
    for field in ["name", "description", "image_url", "address", "rating", "price", "open_time", "city_id"]:
        if field in data:
            setattr(attr, field, data[field])
    db.commit()
    db.refresh(attr)
    return attr


@router.get("/attractions/{id}")
def get_attraction(id: int, db: Session = Depends(get_db)):
    attr = db.query(Attraction).filter(Attraction.id == id).first()
    if not attr:
        raise HTTPException(status_code=404, detail="景点不存在")
    return attr


@router.delete("/attractions/{id}")
def delete_attraction(id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    db.query(Attraction).filter(Attraction.id == id).delete()
    db.commit()
    return {"message": "已删除"}


# ══════════════════════════════════════════════════════════════════════
# Restaurants
# ══════════════════════════════════════════════════════════════════════

@router.get("/restaurants", response_model=list[RestaurantResponse])
def list_restaurants(city_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Restaurant)
    if city_id:
        q = q.filter(Restaurant.city_id == city_id)
    return q.order_by(Restaurant.rating.desc()).all()


# ══════════════════════════════════════════════════════════════════════
# Upload
# ══════════════════════════════════════════════════════════════════════

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_file(file: UploadFile = File(...), _=Depends(require_auth)):
    ext = os.path.splitext(file.filename or ".png")[1].lower()
    if ext not in {".jpg", ".jpeg", ".png", ".gif", ".webp"}:
        raise HTTPException(status_code=400, detail="仅支持图片格式")
    filename = uuid.uuid4().hex + ext
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(await file.read())
    return {"url": f"/static/uploads/{filename}"}


# ══════════════════════════════════════════════════════════════════════
# Travel Notes (游记)
# ══════════════════════════════════════════════════════════════════════

def _build_note_response(n: TravelNote, user: User, db: Session) -> TravelNoteResponse:
    author = db.query(User).filter(User.id == n.user_id).first()
    liked = db.query(NoteLike).filter(NoteLike.note_id == n.id, NoteLike.user_id == user.id).first() if user else None
    faved = db.query(Favorite).filter(Favorite.user_id == user.id, Favorite.item_type == "note", Favorite.item_id == n.id).first() if user else None
    return TravelNoteResponse(
        id=n.id, user_id=n.user_id,
        username=author.username if author else "", avatar_url=author.avatar_url or "",
        title=n.title, content=n.content, city=n.city or "",
        image_urls=n.image_urls or "[]", video_urls=n.video_urls or "[]",
        rating=n.rating or 0, likes_count=n.likes_count, status=n.status or "published",
        is_liked=bool(liked), is_favorited=bool(faved),
        created_at=str(n.created_at) if n.created_at else "",
    )


@router.get("/notes")
def list_notes(
    city: str = "",
    keyword: str = "",
    my: str = "",
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    q = db.query(TravelNote)

    # Filter: drafts only for current user
    if my == "drafts":
        q = q.filter(TravelNote.user_id == user.id, TravelNote.status == "draft")
    elif my == "mine":
        q = q.filter(TravelNote.user_id == user.id)
    else:
        q = q.filter(TravelNote.status == "published")

    if city:
        q = q.filter(TravelNote.city == city)
    if keyword:
        q = q.filter(TravelNote.title.ilike(f"%{keyword}%") | TravelNote.content.ilike(f"%{keyword}%"))

    total = q.count()
    notes = q.order_by(TravelNote.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    items = [_build_note_response(n, user, db) for n in notes]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/notes")
def create_note(data: TravelNoteCreate, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    note = TravelNote(user_id=user.id, **data.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return {"message": "发布成功" if data.status == "published" else "草稿已保存", "id": note.id, "status": note.status}


@router.put("/notes/{note_id}")
def update_note(note_id: int, data: TravelNoteUpdate, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    note = db.query(TravelNote).filter(TravelNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="游记不存在")
    if note.user_id != user.id:
        raise HTTPException(status_code=403, detail="无权编辑")
    for field, val in data.model_dump(exclude_unset=True).items():
        setattr(note, field, val)
    db.commit()
    db.refresh(note)
    return {"message": "更新成功", "id": note.id, "status": note.status}


@router.delete("/notes/{note_id}")
def delete_note(note_id: int, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    note = db.query(TravelNote).filter(TravelNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="游记不存在")
    if note.user_id != user.id and user.role.value != "admin":
        raise HTTPException(status_code=403, detail="无权删除")

    # Cascade: delete likes → comments → favorites → note
    db.query(NoteLike).filter(NoteLike.note_id == note_id).delete()
    db.query(NoteComment).filter(NoteComment.note_id == note_id).delete()
    db.query(Favorite).filter(Favorite.item_type == "note", Favorite.item_id == note_id).delete()
    db.delete(note)
    db.commit()
    return {"message": "已删除"}


# ══════════════════════════════════════════════════════════════════════
# Comments (评论)
# ══════════════════════════════════════════════════════════════════════

@router.get("/notes/{note_id}/comments", response_model=list[CommentResponse])
def list_comments(note_id: int, db: Session = Depends(get_db)):
    comments = db.query(NoteComment).filter(NoteComment.note_id == note_id).order_by(NoteComment.created_at).all()
    result = []
    for c in comments:
        u = db.query(User).filter(User.id == c.user_id).first()
        reply_user = db.query(User).filter(User.id == c.reply_to_user_id).first() if c.reply_to_user_id else None
        result.append(CommentResponse(
            id=c.id, user_id=c.user_id,
            username=u.username if u else "",
            avatar_url=u.avatar_url if u else "",
            content=c.content, image_urls=c.image_urls or "[]",
            parent_id=c.parent_id, reply_to_user_id=c.reply_to_user_id,
            reply_to_username=reply_user.username if reply_user else "",
            created_at=str(c.created_at) if c.created_at else "",
        ))
    return result


@router.post("/notes/{note_id}/comments")
def create_comment(note_id: int, data: CommentCreate, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    note = db.query(TravelNote).filter(TravelNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="游记不存在")
    c = NoteComment(
        note_id=note_id, user_id=user.id,
        content=data.content, image_urls=data.image_urls,
        parent_id=data.parent_id, reply_to_user_id=data.reply_to_user_id,
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"message": "评论成功", "id": c.id}


# ══════════════════════════════════════════════════════════════════════
# Likes
# ══════════════════════════════════════════════════════════════════════

@router.post("/notes/{note_id}/like")
def toggle_like(note_id: int, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    existing = db.query(NoteLike).filter(NoteLike.note_id == note_id, NoteLike.user_id == user.id).first()
    note = db.query(TravelNote).filter(TravelNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="游记不存在")

    if existing:
        db.delete(existing)
        note.likes_count = max(0, note.likes_count - 1)
        db.commit()
        return {"liked": False, "likes_count": note.likes_count}
    else:
        db.add(NoteLike(note_id=note_id, user_id=user.id))
        note.likes_count += 1
        db.commit()
        return {"liked": True, "likes_count": note.likes_count}


# ══════════════════════════════════════════════════════════════════════
# Favorites
# ══════════════════════════════════════════════════════════════════════

@router.get("/favorites", response_model=list[FavoriteResponse])
def list_favorites(user: User = Depends(require_auth), db: Session = Depends(get_db)):
    favs = db.query(Favorite).filter(Favorite.user_id == user.id).order_by(Favorite.created_at.desc()).all()
    return [FavoriteResponse(id=f.id, item_type=f.item_type, item_id=f.item_id, created_at=str(f.created_at) if f.created_at else "") for f in favs]


@router.post("/favorites")
def toggle_favorite(item_type: str, item_id: int, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    existing = db.query(Favorite).filter(
        Favorite.user_id == user.id,
        Favorite.item_type == item_type,
        Favorite.item_id == item_id,
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"favorited": False}
    db.add(Favorite(user_id=user.id, item_type=item_type, item_id=item_id))
    db.commit()
    return {"favorited": True}
