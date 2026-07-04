import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from models.knowledge_doc import KnowledgeDoc
from schemas.common import KnowledgeDocResponse
from routers.auth import require_auth, require_admin
from ai.agent import (
    query_weather, estimate_budget, generate_packing_list,
    plan_itinerary, food_radar, rag_query,
    fetch_weather, fetch_weather_global, fetch_exchange_rate,
    validate_city, ask_deepseek,
    DEEPSEEK_API_KEY, client, MODEL,
)
from ai.rag import add_document, search_documents

router = APIRouter(prefix="/api/ai", tags=["ai"])

# ── Smart Tools ────────────────────────────────────────────────────

@router.get("/weather")
def api_weather(city: str, days: int = 7):
    err = validate_city(city)
    if err: return {"answer": err}
    real = fetch_weather(city, min(days, 7))
    if real: return {"answer": real}
    global_w = fetch_weather_global(city, min(days, 7))
    if global_w: return {"answer": global_w}
    return {"answer": f"未找到「{city}」的实时天气数据"}


@router.get("/budget")
def api_budget(city: str, days: int, people: int = 1, budget: int = 3000):
    err = validate_city(city)
    if err: return {"answer": err}
    return {"answer": estimate_budget(city, days, people, budget)}


@router.get("/packing")
def api_packing(city: str, days: int, season: str = "春季"):
    err = validate_city(city)
    if err: return {"answer": err}
    return {"answer": generate_packing_list(city, days, season)}


@router.get("/itinerary")
def api_itinerary(city: str, days: int, interests: str = "综合"):
    err = validate_city(city)
    if err: return {"answer": err}
    return {"answer": plan_itinerary(city, days, interests)}


@router.get("/food")
def api_food(city: str, cuisine: str = ""):
    err = validate_city(city)
    if err: return {"answer": err}
    return {"answer": food_radar(city, cuisine)}


# ── RAG Knowledge Base ────────────────────────────────────────────

@router.post("/knowledge/upload", response_model=KnowledgeDocResponse)
async def upload_knowledge(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _=Depends(require_auth),
):
    ext = os.path.splitext(file.filename or ".txt")[1].lower()
    if ext not in {".pdf", ".txt", ".docx", ".doc"}:
        raise HTTPException(status_code=400, detail="仅支持 PDF 和 TXT 格式")

    save_dir = os.path.join(os.path.dirname(__file__), "..", "static", "knowledge")
    os.makedirs(save_dir, exist_ok=True)

    import uuid
    filename = uuid.uuid4().hex + ext
    filepath = os.path.join(save_dir, filename)

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    # Index into vector store
    try:
        chunks = add_document(filepath, ext.replace(".", ""), file.filename or filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文档索引失败：{str(e)[:200]}")

    doc = KnowledgeDoc(
        filename=file.filename or filename,
        file_path=filepath,
        file_type=ext.replace(".", ""),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return KnowledgeDocResponse(
        id=doc.id,
        filename=doc.filename,
        file_type=doc.file_type,
        uploaded_at=str(doc.uploaded_at) if doc.uploaded_at else "",
    )


@router.get("/knowledge/list", response_model=list[KnowledgeDocResponse])
def list_knowledge(db: Session = Depends(get_db)):
    docs = db.query(KnowledgeDoc).order_by(KnowledgeDoc.uploaded_at.desc()).all()
    return [
        KnowledgeDocResponse(
            id=d.id, filename=d.filename, file_type=d.file_type,
            uploaded_at=str(d.uploaded_at) if d.uploaded_at else "",
        )
        for d in docs
    ]


@router.delete("/knowledge/{doc_id}")
def delete_knowledge(doc_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    doc = db.query(KnowledgeDoc).filter(KnowledgeDoc.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    if os.path.exists(doc.file_path):
        os.remove(doc.file_path)
    db.delete(doc)
    db.commit()
    return {"message": "已删除"}


@router.post("/knowledge/query")
def query_knowledge(question: dict, _=Depends(require_auth)):
    q = question.get("question", "")
    context = search_documents(q)
    answer = rag_query(q, context)
    return {"answer": answer}


# ── AI Travel Chat Assistant ───────────────────────────────────────

from ai.agent import ask_deepseek

CHAT_SYSTEM_PROMPT = """你是"旅行小助手"，一位专业、热情、细致的AI旅行规划师。

## 你的能力
- 根据用户的目的地、预算、时间、偏好，定制完整的旅行方案
- 推荐景点、美食、住宿、交通方式
- 提供天气预报、打包清单、预算估算、每日行程安排
- 分享当地文化习俗、旅行贴士、注意事项
- 根据用户的反馈实时调整方案

## 回答风格
- 用中文回复，语气亲切友好，像朋友在帮忙规划
- 方案要具体实用，包含时间安排、大致价格、交通建议
- 善用 Markdown 排版，用表格、列表、emoji 让方案清晰易读
- 如果用户信息不完整（没告诉目的地/天数/预算），主动追问
- 每次给出方案后，询问是否需要调整

## 预算参考（人均/天）
- 经济型：300-500元（青旅+街边小吃+公共交通）
- 舒适型：500-1000元（经济酒店+特色餐厅+打车）
- 豪华型：1000-2000+元（星级酒店+精致餐饮+包车）

现在，请热情地和用户打招呼，开始规划他们的完美旅行吧！"""

# Simple in-memory conversation store (session_id -> messages)
chat_sessions: dict[str, list[dict]] = {}


@router.post("/chat")
def chat(payload: dict, _=Depends(require_auth)):
    session_id = payload.get("session_id", "default")
    user_message = payload.get("message", "")

    if not user_message.strip():
        return {"reply": "请告诉我你想去哪里旅行，或者有什么问题想咨询？"}

    # Load or init session history
    if session_id not in chat_sessions:
        chat_sessions[session_id] = [{"role": "system", "content": CHAT_SYSTEM_PROMPT}]

    history = chat_sessions[session_id]
    history.append({"role": "user", "content": user_message})

    # Keep last 20 messages to avoid token overflow
    recent = history[-21:] if len(history) > 21 else history

    try:
        reply = ask_deepseek_with_history(recent)
        history.append({"role": "assistant", "content": reply})
    except Exception as e:
        reply = f"抱歉，AI服务暂时不可用：{str(e)[:200]}"

    return {"reply": reply, "session_id": session_id}


@router.delete("/chat/{session_id}")
def clear_chat(session_id: str):
    chat_sessions.pop(session_id, None)
    return {"message": "会话已清除"}


def ask_deepseek_with_history(messages: list[dict]) -> str:
    """Chat completion with conversation history."""
    if not DEEPSEEK_API_KEY:
        return "DeepSeek API Key 未配置，请设置后重试。"

    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=2048,
        )
        return resp.choices[0].message.content or ""
    except Exception as e:
        return f"AI 调用失败：{str(e)[:300]}"


# ── Translation ───────────────────────────────────────────────────

@router.get("/translate")
def api_translate(text: str, target: str = "中文"):
    """Translate text to target language, with pronunciation guides."""
    prompt = (
        f"请将以下文本翻译成{target}。\n"
        f"要求：\n"
        f"1. 给出翻译结果\n"
        f"2. 附带读音/音标：中文附带拼音，英文附带国际音标，日文附带罗马字，韩文附带罗马字，其他语言附带近似中文读音\n"
        f"3. 用格式：**翻译** xxx\n   **读音** xxx\n\n"
        f"原文：{text}"
    )
    answer = ask_deepseek(
        "你是专业的多语种翻译专家，精通全球各语言。翻译准确地道自然。"
        "每次翻译都附带标准读音/音标/拼音。用清晰格式输出。",
        prompt,
        temperature=0.3,
    )
    return {"answer": answer}


# ── Visa Inquiry ──────────────────────────────────────────────────

@router.get("/visa")
def api_visa(nationality: str, destination: str):
    """Look up visa requirements for a given nationality traveling to destination."""
    prompt = (
        f"请查询{ nationality }公民前往{destination}的签证要求。"
        f"必须使用 Markdown 表格格式回答！\n"
        f"表格列：签证类型 | 办理流程 | 所需材料 | 费用 | 办理时间 | 有效期与停留期 | 注意事项\n"
        f"表格行：免签、落地签、电子签、贴纸签（不适用则标注「-」）\n"
        f"表格内容用分号分隔每个单元格里的多条信息。"
        f"表格后补充关键提示。如果信息不确定，标注「仅供参考」。"
    )
    answer = ask_deepseek(
        "你是专业的签证咨询顾问，熟悉世界各国签证政策。"
        "用清晰的 Markdown 格式回答，包含表格和分项说明。",
        prompt,
        temperature=0.3,
    )
    return {"answer": answer}


# ── Universal Toolbox ─────────────────────────────────────────────

TOOL_PROMPTS = {
    "exchange": {
        "system": "你是专业的外汇分析师，提供实时汇率参考和换汇建议。",
        "template": (
            "请提供以下货币兑换信息：\n"
            "兑换金额：{amount} {from_currency}\n"
            "目标货币：{to_currency}\n"
            "包括：当前参考汇率、兑换后金额、汇率趋势简要分析、"
            "在哪里换汇最划算（银行/机场/支付宝/ATM）、换汇小贴士。"
        ),
    },
    "culture": {
        "system": "你是跨文化交流专家，熟悉世界各地的风俗习惯和社交礼仪。",
        "template": (
            "请介绍{destination}当地的文化习俗和社交礼仪。\n"
            "包括：问候方式、用餐礼仪、着装建议、禁忌行为、"
            "小费习惯、拍照注意事项、宗教场所规范、节日庆典。"
        ),
    },
    "emergency": {
        "system": "你是旅行安全顾问，提供目的地紧急用语和求救指南。",
        "template": (
            "请为前往{destination}的旅行者提供实用紧急用语和求救指南。\n"
            "语言：{language}\n"
            "包括：10句最常用紧急用语（原文+发音+中文）、紧急电话号码、"
            "中国大使馆/领事馆联系方式、遇到紧急情况的处理步骤。"
        ),
    },
    "timezone": {
        "system": "你是时区换算专家，提供全球时区信息。",
        "template": (
            "请比较以下两个地点的时区信息：\n"
            "出发地：{from_city}\n"
            "目的地：{to_city}\n"
            "包括：两地各自的时区和当前时间、时差几小时、"
            "夏令时影响、倒时差建议、最佳通话时间段。"
        ),
    },
    "photo": {
        "system": "你是资深旅行摄影师，熟悉全球最佳拍照打卡地点。",
        "template": (
            "请推荐{destination}的最佳拍照打卡地点。\n"
            "拍摄风格偏好：{style}\n"
            "包括：10个最出片的机位、最佳拍摄时间（日出/日落/夜景）、"
            "构图技巧、穿搭建议、避开人群的技巧。"
        ),
    },
    "shopping": {
        "system": "你是旅行购物达人，熟悉各地特产和购物攻略。",
        "template": (
            "请提供{destination}的购物攻略。\n"
            "购物偏好：{preference}\n"
            "包括：必买特产清单（附参考价格）、最佳购物地点、"
            "砍价技巧、退税攻略、禁带物品提醒、行李打包建议。"
        ),
    },
    "health": {
        "system": "你是旅行医学顾问，提供目的地健康与防疫建议。",
        "template": (
            "请提供前往{destination}的健康与防疫建议。\n"
            "出行季节：{season}\n"
            "包括：建议疫苗、常见传染病及预防、必备药品清单、"
            "饮食安全（能不能喝自来水）、医疗保险建议、高原/极寒/酷热注意事项。"
        ),
    },
    "transport": {
        "system": "你是旅行交通规划师，熟悉各地公共交通系统。",
        "template": (
            "请提供{destination}的交通出行攻略。\n"
            "出发区域：{from_area}\n"
            "包括：机场到市区交通（时间/费用）、市内地铁/公交/打车、"
            "是否推荐租车、交通卡推荐、避免堵车时段、共享单车/电动车的使用。"
        ),
    },
}


@router.get("/toolbox")
def api_toolbox(
    tool: str,
    destination: str = "",
    from_city: str = "",
    from_currency: str = "CNY",
    to_currency: str = "USD",
    amount: str = "1000",
    language: str = "",
    style: str = "综合",
    preference: str = "综合",
    season: str = "春季",
    from_area: str = "",
):
    """Multi-purpose travel tool covering 8 categories."""
    cfg = TOOL_PROMPTS.get(tool)
    if not cfg:
        return {"answer": f"未知工具类型：{tool}，支持：{', '.join(TOOL_PROMPTS.keys())}"}

    # Exchange rate: try real-time first
    if tool == "exchange":
        try:
            amt = float(amount)
        except ValueError:
            amt = 1
        real = fetch_exchange_rate(from_currency, to_currency, amt)
        if real:
            return {"answer": real, "tool": tool}

    user_prompt = cfg["template"].format(
        destination=destination or "当地",
        from_city=from_city or "北京",
        to_city=destination or "当地",
        from_currency=from_currency, to_currency=to_currency,
        amount=amount, language=language or "当地语言",
        style=style, preference=preference, season=season,
        from_area=from_area or "市中心",
    )
    answer = ask_deepseek(cfg["system"], user_prompt, temperature=0.6)
    return {"answer": answer, "tool": tool}


# ── Travel Calendar ──────────────────────────────────────────────

@router.get("/calendar")
def api_calendar(city: str, preference: str = "综合"):
    err = validate_city(city)
    if err: return {"answer": err}
    prompt = (
        f"目的地：{city}，偏好：{preference}。\n"
        f"请提供该目的地的最佳旅行时间指南：\n"
        f"1. 各月气候特点表格（月份 | 均温 | 天气 | 适合活动 | 推荐指数）\n"
        f"2. 旺季/淡季/平季划分及优缺点\n"
        f"3. 重要节日和活动日历\n"
        f"4. 针对'{preference}'偏好的最佳出行月份建议\n"
        f"5. 预订建议和注意事项\n"
        f"用中文 Markdown 表格格式输出。"
    )
    answer = ask_deepseek("你是旅行季节规划师，精通全球旅游季节性和节庆活动。", prompt, temperature=0.5)
    return {"answer": answer}


# ── Global Search ────────────────────────────────────────────────

@router.get("/search")
def global_search(q: str, db: Session = Depends(get_db), _=Depends(require_auth)):
    from models.city import City
    from models.attraction import Attraction
    from models.travel_note import TravelNote
    results = []
    for c in db.query(City).filter(City.name.ilike(f"%{q}%")).limit(5).all():
        results.append({"type": "city", "id": c.id, "name": c.name, "desc": c.description or ""})
    for a in db.query(Attraction).filter(Attraction.name.ilike(f"%{q}%")).limit(5).all():
        results.append({"type": "attraction", "id": a.id, "name": a.name, "desc": a.description or ""})
    for n in db.query(TravelNote).filter(TravelNote.title.ilike(f"%{q}%") | TravelNote.content.ilike(f"%{q}%")).limit(5).all():
        results.append({"type": "note", "id": n.id, "name": n.title, "desc": n.content[:100] if n.content else ""})
    return {"results": results[:15]}


# ── Notifications ────────────────────────────────────────────────

@router.get("/notifications")
def list_notifications(user = Depends(require_auth), db: Session = Depends(get_db)):
    from models.user import User
    from models.travel_note import NoteComment, NoteLike, TravelNote
    last_read = user.last_read_notif_at
    notifs = []
    user_notes = db.query(TravelNote).filter(TravelNote.user_id == user.id).all()
    user_note_ids = [n.id for n in user_notes]
    if user_note_ids:
        likes = db.query(NoteLike).filter(NoteLike.note_id.in_(user_note_ids)).order_by(NoteLike.created_at.desc()).limit(10).all()
        for lk in likes:
            liker = db.query(User).filter(User.id == lk.user_id).first()
            note = db.query(TravelNote).filter(TravelNote.id == lk.note_id).first()
            if liker and note and liker.id != user.id:
                notifs.append({"id": f"like_{lk.id}", "type": "like", "content": f"{liker.username} 赞了你的游记《{note.title}》", "time": str(lk.created_at)[:16] if lk.created_at else "", "read": bool(last_read and lk.created_at and lk.created_at <= last_read)})
        comments = db.query(NoteComment).filter(NoteComment.note_id.in_(user_note_ids)).order_by(NoteComment.created_at.desc()).limit(10).all()
        for cm in comments:
            commenter = db.query(User).filter(User.id == cm.user_id).first()
            note = db.query(TravelNote).filter(TravelNote.id == cm.note_id).first()
            if commenter and note and commenter.id != user.id:
                notifs.append({"id": f"comment_{cm.id}", "type": "comment", "content": f"{commenter.username} 评论了《{note.title}》：{cm.content[:30]}", "time": str(cm.created_at)[:16] if cm.created_at else "", "read": bool(last_read and cm.created_at and cm.created_at <= last_read)})
    return sorted(notifs, key=lambda x: x["time"], reverse=True)[:20]


@router.put("/notifications/read-all")
def mark_all_notifications_read(user = Depends(require_auth), db: Session = Depends(get_db)):
    from datetime import datetime, timezone
    user.last_read_notif_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "已全部标记为已读"}


# ── Emergency Help ───────────────────────────────────────────────

@router.get("/emergency")
def api_emergency(city: str):
    err = validate_city(city)
    if err: return {"answer": err}
    prompt = (
        f"目的地：{city}。\n"
        f"请提供该目的地的紧急求助信息：\n"
        f"1. 紧急电话号码（警察/急救/消防）\n"
        f"2. 中国大使馆/领事馆地址和联系方式\n"
        f"3. 当地主要医院信息（名称/地址/电话）\n"
        f"4. 常见安全注意事项和诈骗提醒\n"
        f"5. 紧急情况处理步骤（护照丢失/被盗/生病等）\n"
        f"用中文 Markdown 表格格式输出，信息要具体准确。"
        f"如信息不确定请标注「仅供参考」。"
    )
    answer = ask_deepseek("你是旅行安全顾问，提供目的地紧急求助和安全信息。", prompt, temperature=0.3)
    return {"answer": answer}
