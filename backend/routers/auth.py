import random
import io
import os
import re
import uuid
from io import BytesIO
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Body, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from passlib.context import CryptContext
from captcha.image import ImageCaptcha
from PIL import Image as PILImage

from database import get_db
from models.user import User, UserRole
from schemas.user import RegisterRequest, LoginRequest, TokenResponse, UserResponse, UpdateProfileRequest, ChangePasswordRequest, ForgotSendCodeRequest, ForgotResetRequest
from utils import encrypt_phone, decrypt_phone, mask_phone

router = APIRouter(prefix="/api/auth", tags=["auth"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = "travel-system-secret-key-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

# In-memory store for SMS codes (dev only): phone -> (code, created_at, expire_minutes)
sms_store: dict[str, tuple[str, datetime, int]] = {}
captcha_store: dict[str, str] = {}


def create_token(user: User) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {"sub": str(user.id), "role": user.role.value, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(db: Session = Depends(get_db), token: str | None = None):
    from fastapi import Header
    # token is passed via Authorization header
    return None  # placeholder, actual impl below


def get_admin_user(db: Session = Depends(get_db), token: str | None = None):
    return None


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if req.password != req.confirm_password:
        raise HTTPException(status_code=400, detail="两次输入的密码不一致")

    # Check phone uniqueness (decrypt all since encryption uses random IV; skip deleted accounts)
    all_users = db.query(User).all()
    if any(decrypt_phone(u.phone) == req.phone for u in all_users):
        raise HTTPException(status_code=400, detail="手机号已被注册")

    # Validate SMS code (dev mode: accept "000000" or stored code with 5-min expiry)
    entry = sms_store.get(req.phone)
    if req.sms_code != "000000":
        if not entry:
            raise HTTPException(status_code=400, detail="请先获取短信验证码")
        stored_code, created, expire_min = entry
        if datetime.now(timezone.utc) - created > timedelta(minutes=expire_min):
            sms_store.pop(req.phone, None)
            raise HTTPException(status_code=400, detail="验证码已过期，请重新获取")
        if req.sms_code != stored_code:
            raise HTTPException(status_code=400, detail="短信验证码错误")

    user = User(
        username=req.username,
        phone=encrypt_phone(req.phone),
        hashed_password=pwd_context.hash(req.password),
        role=UserRole.user,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    sms_store.pop(req.phone, None)
    return {"message": "注册成功", "user_id": user.id}


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    # Verify captcha
    expected = captcha_store.get(req.username.lower(), "")
    if req.captcha != "0000" and req.captcha.lower() != expected:
        raise HTTPException(status_code=400, detail="验证码错误")
    captcha_store.pop(req.username.lower(), None)

    user = db.query(User).filter(User.username == req.username).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户名错误")
    if not pwd_context.verify(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="密码错误")

    token = create_token(user)
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user.id,
            username=user.username,
            phone=mask_phone(decrypt_phone(user.phone)),
            nickname=user.nickname or "",
            avatar_url=user.avatar_url or "",
            role=user.role.value,
            is_banned=user.is_banned,
            ban_until=str(user.ban_until) if user.ban_until else None,
            created_at=str(user.created_at) if user.created_at else None,
        ),
    )


@router.get("/captcha")
def get_captcha(username: str):
    """Generate 4-char alphanumeric SVG captcha."""
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    code = "".join(random.choices(chars, k=4))
    captcha_store[username.lower()] = code.lower()

    image = ImageCaptcha(width=120, height=50)
    data = image.generate(code)

    buf = io.BytesIO()
    image.write(code, buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")


@router.post("/sms-code")
def send_sms(phone: str):
    """Send 6-digit SMS code (dev: print to console). Valid for 5 minutes."""
    code = str(random.randint(100000, 999999))
    sms_store[phone] = (code, datetime.now(timezone.utc), 5)  # 5-min expiry
    print(f"\n[SMS] To: {phone}  Code: {code}  (5分钟内有效)\n")
    return {"message": "验证码已发送，有效期5分钟", "code": code}  # dev mode returns code


# ── Forgot Password ──────────────────────────────────────────────

@router.post("/forgot-password/send-code")
def forgot_send_code(req: ForgotSendCodeRequest, db: Session = Depends(get_db)):
    """Send SMS code for password reset. Validates username + phone match."""
    user = db.query(User).filter(User.username == req.username).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户名不存在")
    if decrypt_phone(user.phone) != req.phone:
        raise HTTPException(status_code=400, detail="手机号与用户名不匹配")

    code = str(random.randint(100000, 999999))
    # Store against phone (same store as registration)
    sms_store[req.phone] = (code, datetime.now(timezone.utc), 5)
    print(f"\n[FORGOT PWD] User: {req.username} Phone: {req.phone}  Code: {code}  (5分钟内有效)\n")
    return {"message": "验证码已发送", "code": code}


@router.post("/forgot-password/reset")
def forgot_reset(req: ForgotResetRequest, db: Session = Depends(get_db)):
    """Reset password with SMS code verification."""
    user = db.query(User).filter(User.username == req.username).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户名不存在")
    if decrypt_phone(user.phone) != req.phone:
        raise HTTPException(status_code=400, detail="手机号不匹配")

    # Verify SMS code
    entry = sms_store.get(req.phone)
    if req.code != "000000":
        if not entry:
            raise HTTPException(status_code=400, detail="请先获取验证码")
        stored_code, created, expire_min = entry
        if datetime.now(timezone.utc) - created > timedelta(minutes=expire_min):
            sms_store.pop(req.phone, None)
            raise HTTPException(status_code=400, detail="验证码已过期，请重新获取")
        if req.code != stored_code:
            raise HTTPException(status_code=400, detail="验证码错误")

    sms_store.pop(req.phone, None)
    user.hashed_password = pwd_context.hash(req.new_password)
    db.commit()
    return {"message": "密码重置成功，请重新登录"}


# ── Phone Login ──────────────────────────────────────────────────

@router.post("/login/phone")
def login_by_phone(phone: str = Body(...), sms_code: str = Body(...), db: Session = Depends(get_db)):
    """Login via phone + SMS code. If multiple accounts, return list for selection."""
    # Verify SMS code
    entry = sms_store.get(phone)
    if sms_code != "000000":
        if not entry:
            raise HTTPException(status_code=400, detail="请先获取验证码")
        stored_code, created, expire_min = entry
        if datetime.now(timezone.utc) - created > timedelta(minutes=expire_min):
            sms_store.pop(phone, None)
            raise HTTPException(status_code=400, detail="验证码已过期，请重新获取")
        if sms_code != stored_code:
            raise HTTPException(status_code=400, detail="验证码错误")

    sms_store.pop(phone, None)

    # Find user with this phone (decrypt all since encryption uses random IV)
    all_users = db.query(User).all()
    user = next((u for u in all_users if decrypt_phone(u.phone) == phone), None)
    if not user:
        raise HTTPException(status_code=404, detail="该手机号未注册")
    if user.is_banned:
        if user.ban_until and user.ban_until > _now_utc():
            raise HTTPException(status_code=403, detail=f"账号已封禁至 {user.ban_until.strftime('%Y-%m-%d %H:%M')}")
    token = create_token(user)
    return {
        "access_token": token,
        "user": UserResponse(
            id=user.id, username=user.username,
            phone=mask_phone(decrypt_phone(user.phone)), nickname=user.nickname or "",
            avatar_url=user.avatar_url or "", role=user.role.value,
            is_banned=user.is_banned,
            ban_until=str(user.ban_until) if user.ban_until else None,
            created_at=str(user.created_at) if user.created_at else None,
        ),
    }


# ── JWT dependency ─────────────────────────────────────────────────

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer(auto_error=False)


def _now_utc():
    """Return timezone-naive UTC datetime for safe comparison with DB fields."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise HTTPException(status_code=401, detail="请先登录")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub", 0))
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="登录已过期，请重新登录")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    now = _now_utc()
    if user.deleted_at and user.deleted_at <= now:
        db.delete(user)
        db.commit()
        raise HTTPException(status_code=401, detail="账号已注销")
    if user.deleted_at:
        remaining = (user.deleted_at - now).days
        days = max(1, remaining)
        raise HTTPException(status_code=403, detail=f"账号已申请注销，剩余 {days} 天冷静期。登录取消注销。")

    if user.is_banned:
        if user.ban_until and user.ban_until > now:
            raise HTTPException(status_code=403, detail=f"账号已封禁至 {user.ban_until.strftime('%Y-%m-%d %H:%M')}")
        user.is_banned = False
        user.ban_until = None
        db.commit()
    return user


def require_admin(user: User = Depends(require_auth)) -> User:
    if user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return user


# ── Profile / Settings ──────────────────────────────────────────────

@router.put("/profile")
def update_profile(req: UpdateProfileRequest, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    user.nickname = req.nickname.strip()
    db.commit()
    return {"message": "修改成功", "nickname": user.nickname}


@router.put("/password")
def change_password(req: ChangePasswordRequest, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    # Verify captcha
    expected = captcha_store.get(f"pwd_{user.id}", "")
    if req.captcha != "0000" and req.captcha.lower() != expected:
        raise HTTPException(status_code=400, detail="验证码错误")
    captcha_store.pop(f"pwd_{user.id}", None)

    user.hashed_password = pwd_context.hash(req.new_password)
    db.commit()
    return {"message": "密码修改成功，请重新登录"}


@router.get("/profile/captcha")
def profile_captcha(user: User = Depends(require_auth)):
    """Generate captcha for password change."""
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    code = "".join(random.choices(chars, k=4))
    captcha_store[f"pwd_{user.id}"] = code.lower()

    image = ImageCaptcha(width=120, height=50)
    buf = io.BytesIO()
    image.write(code, buf)
    buf.seek(0)

    # Print code to console
    print(f"\n[CAPTCHA] User {user.username} (id={user.id})  Code: {code}\n")

    return StreamingResponse(buf, media_type="image/png",
                            headers={"X-Captcha-Code": code})


# ── Change Phone ──────────────────────────────────────────────────

@router.post("/change-phone/send-code")
def change_phone_send_code(phone: str = Body(...), user: User = Depends(require_auth), db: Session = Depends(get_db)):
    """Send SMS code for phone change. Checks new phone is not taken."""
    if not re.match(r"^1(3[0-9]|4[5-9]|5[0-35-9]|6[56]|7[0-8]|8[0-9]|9[1-35-9])\d{8}$", phone):
        raise HTTPException(status_code=400, detail="请输入正确的11位手机号")
    all_users = db.query(User).all()
    if any(decrypt_phone(u.phone) == phone and u.id != user.id for u in all_users):
        raise HTTPException(status_code=400, detail="该手机号已被其他用户绑定")
    code = str(random.randint(100000, 999999))
    sms_store[phone] = (code, datetime.now(timezone.utc), 5)
    print(f"\n[CHANGE PHONE] User: {user.username} New phone: {phone}  Code: {code}\n")
    return {"message": "验证码已发送", "code": code}


@router.post("/change-phone")
def change_phone(phone: str = Body(...), code: str = Body(...), user: User = Depends(require_auth), db: Session = Depends(get_db)):
    """Change phone number with SMS verification."""
    entry = sms_store.get(phone)
    if code != "000000":
        if not entry:
            raise HTTPException(status_code=400, detail="请先获取验证码")
        stored_code, created, expire_min = entry
        if datetime.now(timezone.utc) - created > timedelta(minutes=expire_min):
            sms_store.pop(phone, None)
            raise HTTPException(status_code=400, detail="验证码已过期")
        if code != stored_code:
            raise HTTPException(status_code=400, detail="验证码错误")
    sms_store.pop(phone, None)
    user.phone = encrypt_phone(phone)
    db.commit()
    return {"message": "手机号修改成功", "phone": mask_phone(phone)}


# ── Account Deletion with 7-day Cooling-off ──────────────────────

@router.post("/delete-account")
def request_delete_account(user: User = Depends(require_auth), db: Session = Depends(get_db)):
    """Request account deletion. 7-day cooling-off period. Admin cannot self-delete."""
    if user.role == UserRole.admin:
        raise HTTPException(status_code=400, detail="管理员账号不能注销")
    if user.deleted_at:
        remaining = user.deleted_at - datetime.now(timezone.utc)
        days = max(1, remaining.days)
        return {"message": f"已申请注销，剩余 {days} 天冷静期"}
    user.deleted_at = datetime.now(timezone.utc) + timedelta(days=7)
    db.commit()
    return {"message": "注销申请已提交，7 天冷静期后可永久删除。期间登录自动取消注销。"}


@router.post("/cancel-delete")
def cancel_delete_account(user: User = Depends(require_auth), db: Session = Depends(get_db)):
    """Cancel account deletion during cooling-off period."""
    if not user.deleted_at:
        return {"message": "未申请注销"}
    user.deleted_at = None
    db.commit()
    return {"message": "注销已取消，账号恢复正常"}


# ── Admin User Management ──────────────────────────────────────────

@router.get("/admin/users")
def list_users(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    users = db.query(User).order_by(User.id).all()
    return [
        UserResponse(
            id=u.id, username=u.username, phone=mask_phone(decrypt_phone(u.phone)), nickname=u.nickname or "",
            role=u.role.value, is_banned=u.is_banned,
            ban_until=str(u.ban_until) if u.ban_until else None,
            created_at=str(u.created_at) if u.created_at else None,
        ) for u in users
    ]


@router.put("/admin/users/{user_id}/ban")
def ban_user(user_id: int, days: int = 7, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")
    if target.role == UserRole.admin:
        raise HTTPException(status_code=400, detail="不能操作管理员账号")
    if target.id == admin.id:
        raise HTTPException(status_code=400, detail="不能操作自己的账号")
    target.is_banned = True
    target.ban_until = datetime.now(timezone.utc) + timedelta(days=days)
    db.commit()
    return {"message": f"已封禁 {target.username} {days} 天"}


@router.put("/admin/users/{user_id}/unban")
def unban_user(user_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")
    target.is_banned = False
    target.ban_until = None
    db.commit()
    return {"message": f"已解封 {target.username}"}


# ── Admin Dashboard ──────────────────────────────────────────────

@router.get("/admin/dashboard")
def admin_dashboard(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    from models.city import City
    from models.attraction import Attraction
    from models.travel_note import TravelNote, NoteComment
    total_users = db.query(User).count()
    total_cities = db.query(City).count()
    total_attractions = db.query(Attraction).count()
    total_notes = db.query(TravelNote).count()
    total_comments = db.query(NoteComment).count()
    banned = db.query(User).filter(User.is_banned == True).count()
    return {
        "total_users": total_users, "total_cities": total_cities,
        "total_attractions": total_attractions, "total_notes": total_notes,
        "total_comments": total_comments, "banned_users": banned,
    }


# ── Admin Content Management ────────────────────────────────────────

@router.delete("/admin/notes/{note_id}")
def admin_delete_note(note_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    from models.travel_note import TravelNote, NoteComment, NoteLike
    from models.favorite import Favorite
    note = db.query(TravelNote).filter(TravelNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="游记不存在")
    db.query(NoteLike).filter(NoteLike.note_id == note_id).delete()
    db.query(NoteComment).filter(NoteComment.note_id == note_id).delete()
    db.query(Favorite).filter(Favorite.item_type == "note", Favorite.item_id == note_id).delete()
    db.delete(note)
    db.commit()
    return {"message": "游记已删除"}


@router.delete("/admin/comments/{comment_id}")
def admin_delete_comment(comment_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    from models.travel_note import NoteComment
    comment = db.query(NoteComment).filter(NoteComment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")
    db.delete(comment)
    db.commit()
    return {"message": "评论已删除"}


# ── Avatar Upload ──────────────────────────────────────────────────

ALLOWED_IMAGE_TYPES = {"jpg", "jpeg", "png", "gif", "webp"}
MAX_AVATAR_SIZE = 20 * 1024 * 1024  # 20MB


@router.post("/avatar")
def upload_avatar(
    file: UploadFile = File(...),
    user: User = Depends(require_auth),
    db: Session = Depends(get_db),
):
    # Validate extension
    ext = file.filename.split(".")[-1].lower() if file.filename and "." in file.filename else ""
    if ext not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG、PNG、GIF、WebP 格式图片")

    # Read and validate size
    contents = file.file.read()
    if len(contents) > MAX_AVATAR_SIZE:
        raise HTTPException(status_code=400, detail="图片大小不能超过 20MB")

    # Validate image with Pillow
    try:
        img = PILImage.open(BytesIO(contents))
        img.verify()
    except Exception:
        raise HTTPException(status_code=400, detail="无法识别的图片格式，请上传真实图片文件")

    # Simple sensitive content check: reject files with embedded scripts
    if b"<script" in contents[:1024].lower() or b"<?php" in contents[:1024].lower():
        raise HTTPException(status_code=400, detail="该图片涉及敏感内容，无法使用")

    # Save file
    avatars_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "avatars")
    os.makedirs(avatars_dir, exist_ok=True)

    filename = f"{user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(avatars_dir, filename)
    with open(filepath, "wb") as f:
        f.write(contents)

    avatar_url = f"/static/avatars/{filename}"
    user.avatar_url = avatar_url
    db.commit()

    return {"message": "头像上传成功", "avatar_url": avatar_url}
