import os
import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from database import get_db
from sqlalchemy.orm import Session

router = APIRouter(prefix="/api/stickers", tags=["stickers"])

STICKERS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "stickers")
STICKERS_JSON = os.path.join(STICKERS_DIR, "manifest.json")
ALLOWED_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"}
MAX_SIZE = 5 * 1024 * 1024  # 5MB per sticker


def _load_manifest() -> list[dict]:
    os.makedirs(STICKERS_DIR, exist_ok=True)
    if not os.path.exists(STICKERS_JSON):
        _save_manifest([])
    with open(STICKERS_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_manifest(data: list[dict]):
    os.makedirs(STICKERS_DIR, exist_ok=True)
    with open(STICKERS_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _seed_defaults():
    """Seed built-in sticker packs on first run."""
    existing = _load_manifest()
    if existing:
        return
    defaults = [
        {"id": "s001", "name": "点赞", "url": "https://img.alicdn.com/imgextra/i3/2200724891264/O1CN01WQqKZX1kVK9XGjLqY_!!2200724891264.png", "builtin": True},
        {"id": "s002", "name": "爱心", "url": "https://img.alicdn.com/imgextra/i2/2200724891264/O1CN01qJ2kB41kVK9QmEF0S_!!2200724891264.png", "builtin": True},
        {"id": "s003", "name": "大笑", "url": "https://img.alicdn.com/imgextra/i1/2200724891264/O1CN012GhL501kVK9MKGLbm_!!2200724891264.png", "builtin": True},
        {"id": "s004", "name": "哭", "url": "https://img.alicdn.com/imgextra/i3/2200724891264/O1CN01buSEg01kVK9O8I21y_!!2200724891264.png", "builtin": True},
        {"id": "s005", "name": "OK", "url": "https://img.alicdn.com/imgextra/i2/2200724891264/O1CN01V1fGqo1kVK9ReThOU_!!2200724891264.png", "builtin": True},
        {"id": "s006", "name": "鼓掌", "url": "https://img.alicdn.com/imgextra/i4/2200724891264/O1CN01pmn7Gf1kVK9RmfnOd_!!2200724891264.png", "builtin": True},
    ]
    _save_manifest(defaults)


@router.get("")
def list_stickers():
    return _load_manifest()


@router.post("/upload")
def upload_sticker(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG、PNG、GIF、WebP 格式")
    contents = file.file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(status_code=400, detail="表情包大小不能超过 5MB")

    os.makedirs(STICKERS_DIR, exist_ok=True)
    ext = file.filename.split(".")[-1].lower() if file.filename and "." in file.filename else "png"
    filename = f"sticker_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(STICKERS_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(contents)

    manifest = _load_manifest()
    sticker = {
        "id": f"u_{uuid.uuid4().hex[:8]}",
        "name": file.filename or "表情",
        "url": f"/static/stickers/{filename}",
        "builtin": False,
    }
    manifest.append(sticker)
    _save_manifest(manifest)
    return sticker


@router.delete("/{sticker_id}")
def delete_sticker(sticker_id: str):
    manifest = _load_manifest()
    item = next((s for s in manifest if s["id"] == sticker_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="表情不存在")
    if item.get("builtin"):
        raise HTTPException(status_code=400, detail="内置表情不可删除")
    # Delete file
    filepath = os.path.join(STICKERS_DIR, os.path.basename(item["url"]))
    if os.path.exists(filepath):
        os.remove(filepath)
    manifest = [s for s in manifest if s["id"] != sticker_id]
    _save_manifest(manifest)
    return {"message": "已删除"}
