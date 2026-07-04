"""Personal profile / homepage API."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.travel_note import TravelNote, NoteComment
from models.favorite import Favorite
from routers.auth import require_auth

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("")
def get_profile(user: User = Depends(require_auth), db: Session = Depends(get_db)):
    notes_count = db.query(TravelNote).filter(TravelNote.user_id == user.id, TravelNote.status == "published").count()
    drafts_count = db.query(TravelNote).filter(TravelNote.user_id == user.id, TravelNote.status == "draft").count()
    favorites_count = db.query(Favorite).filter(Favorite.user_id == user.id).count()
    comments_count = db.query(NoteComment).filter(NoteComment.user_id == user.id).count()
    total_likes = db.query(TravelNote).filter(TravelNote.user_id == user.id).all()
    likes_received = sum(n.likes_count for n in total_likes)

    return {
        "user": {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname or "",
            "avatar_url": user.avatar_url or "",
            "role": user.role.value,
            "created_at": str(user.created_at) if user.created_at else "",
        },
        "stats": {
            "notes": notes_count,
            "drafts": drafts_count,
            "favorites": favorites_count,
            "comments": comments_count,
            "likes_received": likes_received,
        },
    }


@router.get("/notes")
def get_my_notes(
    status: str = "published",
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    q = db.query(TravelNote).filter(TravelNote.user_id == user.id, TravelNote.status == status)
    total = q.count()
    notes = q.order_by(TravelNote.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for n in notes:
        items.append({
            "id": n.id, "title": n.title, "city": n.city or "",
            "content": n.content[:150] if n.content else "",
            "image_urls": n.image_urls or "[]",
            "rating": n.rating or 0, "likes_count": n.likes_count,
            "status": n.status or "published",
            "created_at": str(n.created_at) if n.created_at else "",
        })
    return {"items": items, "total": total, "page": page, "page_size": page_size}
