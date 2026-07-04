"""
AI Agent: calls DeepSeek API for smart travel tools.
Uses LangChain for RAG and function-calling patterns.
"""
import os
import httpx
from openai import OpenAI

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
MODEL = "deepseek-chat"

client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)


# ── Real-time data fetchers ──────────────────────────────────────

QWEATHER_API_KEY = os.getenv("QWEATHER_API_KEY", "")

# City name → QWeather LocationID mapping (major Chinese cities)
_CITY_ID_MAP: dict[str, str] = {
    "北京": "101010100", "上海": "101020100", "广州": "101280101", "深圳": "101280601",
    "成都": "101270101", "杭州": "101210101", "武汉": "101200101", "南京": "101190101",
    "西安": "101110101", "重庆": "101040100", "长沙": "101250101", "郑州": "101180101",
    "苏州": "101190401", "天津": "101030100", "厦门": "101230201", "青岛": "101120201",
    "哈尔滨": "101050101", "大连": "101070201", "三亚": "101310201", "昆明": "101290101",
    "济南": "101120101", "合肥": "101220101", "南昌": "101240101", "福州": "101230101",
    "沈阳": "101070101", "长春": "101060101", "太原": "101100101", "石家庄": "101090101",
    "南宁": "101300101", "贵阳": "101260101", "兰州": "101160101", "呼和浩特": "101080101",
    "乌鲁木齐": "101130101", "拉萨": "101140101", "银川": "101170101", "西宁": "101150101",
    "海口": "101310101", "珠海": "101280701", "佛山": "101280801", "东莞": "101281601",
    "桂林": "101300501", "丽江": "101291401", "大理": "101290201", "张家界": "101251101",
    "洛阳": "101180901", "开封": "101180801", "徐州": "101190801", "无锡": "101190201",
    "常州": "101191101", "宁波": "101210401", "温州": "101210701", "绍兴": "101210501",
    "黄山": "101221001", "秦皇岛": "101091101", "北海": "101301301", "拉萨": "101140101",
    "日喀则": "101140201", "宜昌": "101200901", "襄阳": "101200201", "岳阳": "101251001",
    "九江": "101240201", "赣州": "101240701", "泉州": "101230501", "漳州": "101230601",
    "烟台": "101120501", "威海": "101121301", "日照": "101121501", "潍坊": "101120601",
    "济宁": "101120701", "临沂": "101120901", "德州": "101120401", "泰安": "101120801",
    "绵阳": "101270401", "乐山": "101271401", "宜宾": "101271101", "南充": "101270501",
    "遵义": "101260201", "安顺": "101260301", "包头": "101080201", "鄂尔多斯": "101080701",
    "唐山": "101090501", "保定": "101090201", "邯郸": "101091001", "沧州": "101090701",
    "大同": "101100201", "运城": "101100801", "临汾": "101100701", "晋中": "101100401",
    "延边": "101060301", "吉林": "101060201", "齐齐哈尔": "101050201", "大庆": "101050901",
    "牡丹江": "101050301", "佳木斯": "101050401", "锦州": "101070701", "丹东": "101070601",
    "营口": "101070801", "盘锦": "101071301", "葫芦岛": "101071401", "鞍山": "101070301",
    "抚顺": "101070401", "本溪": "101070501", "辽阳": "101071001", "铁岭": "101071101",
    "朝阳": "101071201", "延吉": "101060301", "四平": "101060401", "通化": "101060501",
    "白城": "101060601", "辽源": "101060701", "松原": "101060801", "白山": "101060901",
    "香港": "101320101", "澳门": "101330101", "台北": "101340101", "高雄": "101340201",
    "台中": "101340401", "台南": "101340301",
}


def _lookup_city_id(city: str) -> str | None:
    """Find QWeather LocationID for city name. Uses built-in map, then API fallback."""
    # Exact match
    if city in _CITY_ID_MAP:
        return _CITY_ID_MAP[city]
    # Try removing suffix like 市/县/区
    for suffix in ["市", "县", "区", "镇"]:
        stripped = city.rstrip(suffix)
        if stripped in _CITY_ID_MAP:
            return _CITY_ID_MAP[stripped]
    # Partial match
    for k, v in _CITY_ID_MAP.items():
        if city in k or k in city:
            return v
    return None


def validate_city(city: str) -> str | None:
    """Validate city exists. Returns error message or None if valid."""
    if not city or not city.strip():
        return "请输入城市名称"
    c = city.strip()
    if _lookup_city_id(c):
        return None
    try:
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={c}&count=1&language=zh"
        resp = httpx.get(url, timeout=6)
        if resp.status_code == 200 and resp.json().get("results"):
            return None
    except Exception:
        pass
    return f"未找到城市「{c}」，请输入正确的城市名称"


_WEATHER_ICON = {
    "100": "☀️", "101": "☀️", "102": "☀️", "103": "🌤️", "104": "⛅",
    "150": "🌙", "151": "🌙", "152": "🌙", "153": "☁️", "154": "☁️",
    "300": "🌦️", "301": "🌦️", "302": "⛈️", "303": "⛈️", "304": "🌧️",
    "305": "🌧️", "306": "🌧️", "307": "🌧️", "308": "🌧️", "309": "🌧️",
    "310": "🌧️", "311": "🌧️", "312": "🌧️", "313": "🌧️", "314": "🌧️",
    "315": "🌧️", "316": "🌧️", "317": "🌧️", "318": "🌧️",
    "350": "🌦️", "351": "🌦️",
    "400": "🌨️", "401": "🌨️", "402": "🌨️", "403": "❄️", "404": "❄️",
    "405": "❄️", "406": "❄️", "407": "🌨️", "408": "🌨️", "409": "🌨️",
    "410": "🌨️", "456": "🌨️", "457": "🌨️",
    "500": "🌫️", "501": "🌫️", "502": "🌫️", "503": "🌫️", "504": "🌫️",
    "507": "🌫️", "508": "🌫️", "509": "🌫️", "510": "🌫️", "511": "🌫️",
    "512": "🌫️", "513": "🌫️", "514": "🌫️", "515": "🌫️",
    "900": "🔥", "901": "🥵",
}


def fetch_weather(city: str, days: int = 7) -> str | None:
    """Fetch 7-day weather from QWeather (China Meteorological Administration)."""
    if not QWEATHER_API_KEY:
        return None

    try:
        # City lookup: use built-in map
        loc_id = _lookup_city_id(city)
        if not loc_id:
            return None
        city_name = city

        # Fetch current weather + 7-day forecast
        now_url = f"https://devapi.qweather.com/v7/weather/now?location={loc_id}&key={QWEATHER_API_KEY}"
        forecast_url = f"https://devapi.qweather.com/v7/weather/7d?location={loc_id}&key={QWEATHER_API_KEY}"

        now_resp = httpx.get(now_url, timeout=8)
        fc_resp = httpx.get(forecast_url, timeout=8)

        if now_resp.status_code != 200 or fc_resp.status_code != 200:
            return None

        now_data = now_resp.json()
        fc_data = fc_resp.json()

        if now_data.get("code") != "200" or fc_data.get("code") != "200":
            return None

        now = now_data.get("now", {})
        dailies = fc_data.get("daily", [])
        weekdays_cn = ["周日","周一","周二","周三","周四","周五","周六"]

        # ── Current weather ──────────────────────────────
        now_icon = _WEATHER_ICON.get(now.get("icon", ""), "🌍")

        lines = []
        lines.append(f"## {city_name} 实时天气")
        lines.append("")
        lines.append(f"| 指标 | 数值 |")
        lines.append(f"|------|------|")
        lines.append(f"| 天气 | {now_icon} {now.get('text', '?')} |")
        lines.append(f"| 当前温度 | {now.get('temp', '?')}°C |")
        lines.append(f"| 体感温度 | {now.get('feelsLike', '?')}°C |")
        lines.append(f"| 相对湿度 | {now.get('humidity', '?')}% |")
        lines.append(f"| 气压 | {now.get('pressure', '?')} hPa |")
        lines.append(f"| 风向风速 | {now.get('windDir', '?')} {now.get('windScale', '?')}级 |")
        lines.append(f"| 能见度 | {now.get('vis', '?')} km |")
        lines.append("")
        lines.append(f"数据更新时间：{now_data.get('updateTime', '?')}")
        lines.append("")

        # ── 7-day forecast ──────────────────────────────
        days_count = min(days, len(dailies))
        lines.append(f"## 未来 {days_count} 天预报")
        lines.append("")
        lines.append(f"| 日期 | 白天 | 夜间 | 最高 | 最低 | 降雨 | 日出/日落 |")
        lines.append(f"|------|------|------|------|------|------|-----------|")

        for i in range(days_count):
            d = dailies[i]
            date_str = d.get("fxDate", "?")
            try:
                parts = date_str.split("-")
                from datetime import date as dt_date
                dt = dt_date(int(parts[0]), int(parts[1]), int(parts[2]))
                wd = weekdays_cn[dt.weekday()]
                label = f"{parts[1]}月{parts[2]}日 {wd}"
            except:
                label = date_str

            day_icon = _WEATHER_ICON.get(d.get("iconDay", ""), "🌍")
            night_icon = _WEATHER_ICON.get(d.get("iconNight", ""), "🌍")
            day_str = f"{day_icon} {d.get('textDay', '?')}"
            night_str = f"{night_icon} {d.get('textNight', '?')}"
            hi = d.get("tempMax", "?")
            lo = d.get("tempMin", "?")
            precip = d.get("precip", "?")
            sr = d.get("sunrise", "?")
            ss = d.get("sunset", "?")

            lines.append(f"| {label} | {day_str} | {night_str} | {hi}°C | {lo}°C | {precip}mm | {sr}/{ss} |")

        lines.append("")
        lines.append(f"数据来源：和风天气（中国气象局）")
        return "\n".join(lines)

    except Exception:
        return None


def fetch_weather_global(city: str, days: int = 7) -> str | None:
    """Fetch global weather from Open-Meteo (free, no key). Fallback for non-Chinese cities."""
    try:
        # Geocode city name → lat/lon
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=zh"
        resp = httpx.get(geo_url, timeout=8)
        if resp.status_code != 200:
            return None
        results = resp.json().get("results", [])
        if not results:
            return None
        r = results[0]
        lat, lon, city_name = r["latitude"], r["longitude"], r.get("name", city)

        # Fetch forecast
        fc_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m"
            f"&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,precipitation_probability_max,precipitation_sum,uv_index_max"
            f"&timezone=auto&forecast_days={days}"
        )
        fc_resp = httpx.get(fc_url, timeout=10)
        if fc_resp.status_code != 200:
            return None
        data = fc_resp.json()

        cur = data.get("current", {})
        daily = data.get("daily", {})
        weekdays_cn = ["周日","周一","周二","周三","周四","周五","周六"]

        # WMO code → Chinese
        wmo_map = {0:("晴","☀️"),1:("少云","🌤️"),2:("多云","⛅"),3:("阴","☁️"),
                   45:("雾","🌫️"),48:("雾凇","🌫️"),51:("毛毛雨","🌦️"),53:("毛毛雨","🌦️"),
                   55:("毛毛雨","🌦️"),61:("小雨","🌧️"),63:("中雨","🌧️"),65:("大雨","🌧️"),
                   71:("小雪","🌨️"),73:("中雪","🌨️"),75:("大雪","❄️"),77:("雪粒","🌨️"),
                   80:("阵雨","🌦️"),81:("中阵雨","🌦️"),82:("大阵雨","🌧️"),
                   85:("阵雪","🌨️"),86:("大阵雪","❄️"),95:("雷暴","⛈️"),96:("雷暴冰雹","⛈️"),
                   99:("强雷暴","⛈️")}
        def _wmo(code): return wmo_map.get(code, ("未知","❓"))

        cur_desc, cur_icon = _wmo(cur.get("weather_code", -1))
        wdir = cur.get("wind_direction_10m", -1)
        dirs = ["北","东北","东","东南","南","西南","西","西北"]
        wd = dirs[round(wdir/45)%8] if wdir >= 0 else "?"

        lines = []
        lines.append(f"## {city_name} 实时天气")
        lines.append("")
        lines.append(f"| 指标 | 数值 |")
        lines.append(f"|------|------|")
        lines.append(f"| 天气 | {cur_icon} {cur_desc} |")
        lines.append(f"| 当前温度 | {cur.get('temperature_2m', '?')}°C |")
        lines.append(f"| 体感温度 | {cur.get('apparent_temperature', '?')}°C |")
        lines.append(f"| 相对湿度 | {cur.get('relative_humidity_2m', '?')}% |")
        lines.append(f"| 风速风向 | {cur.get('wind_speed_10m', '?')} km/h {wd} |")
        lines.append("")

        dates = daily.get("time", [])
        days_count = min(days, len(dates))
        lines.append(f"## 未来 {days_count} 天预报")
        lines.append("")
        lines.append(f"| 日期 | 白天天气 | 最高 | 最低 | 降雨概率 | 日出/日落 |")
        lines.append(f"|------|------|------|------|------|-----------|")

        for i in range(days_count):
            date_str = dates[i]
            try:
                parts = date_str.split("-")
                from datetime import date as dt_date
                d = dt_date(int(parts[0]), int(parts[1]), int(parts[2]))
                wd = weekdays_cn[d.weekday()]
                label = f"{parts[1]}月{parts[2]}日 {wd}"
            except:
                label = date_str

            dcode = daily.get("weather_code", [])[i] if i < len(daily.get("weather_code", [])) else -1
            desc, icon = _wmo(dcode)
            hi = daily.get("temperature_2m_max",[])[i] if i < len(daily.get("temperature_2m_max",[])) else "?"
            lo = daily.get("temperature_2m_min",[])[i] if i < len(daily.get("temperature_2m_min",[])) else "?"
            pop = daily.get("precipitation_probability_max",[])[i] if i < len(daily.get("precipitation_probability_max",[])) else "?"
            sr = (daily.get("sunrise",[])[i] or "").split("T")[-1][:5] if i < len(daily.get("sunrise",[])) and daily.get("sunrise",[])[i] else "?"
            ss = (daily.get("sunset",[])[i] or "").split("T")[-1][:5] if i < len(daily.get("sunset",[])) and daily.get("sunset",[])[i] else "?"

            lines.append(f"| {label} | {icon} {desc} | {hi}°C | {lo}°C | {pop}% | {sr}/{ss} |")

        lines.append("")
        lines.append("数据来源：Open-Meteo 全球气象模型")
        return "\n".join(lines)
    except Exception:
        return None


def fetch_exchange_rate(from_code: str, to_code: str, amount: float = 1) -> str | None:
    """Fetch real-time exchange rate from frankfurter.app (free, no API key)."""
    try:
        url = f"https://api.frankfurter.app/latest?from={from_code}&to={to_code}"
        resp = httpx.get(url, timeout=10)
        if resp.status_code != 200:
            return None
        data = resp.json()
        rate = data.get("rates", {}).get(to_code, 0)
        if rate == 0:
            return None
        converted = amount * rate
        return (
            f"## 💱 实时汇率\n\n"
            f"- **{amount} {from_code}** = **{converted:.2f} {to_code}**\n"
            f"- 当前汇率：1 {from_code} = {rate:.4f} {to_code}\n"
            f"- 汇率更新时间：{data.get('date', '?')}\n"
            f"- 数据来源：欧洲央行参考汇率"
        )
    except Exception:
        return None


def ask_deepseek(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    """Simple chat completion with DeepSeek."""
    if not DEEPSEEK_API_KEY:
        return "DeepSeek API Key 未配置，请设置 DEEPSEEK_API_KEY 环境变量。"

    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=2048,
        )
        return resp.choices[0].message.content or ""
    except Exception as e:
        return f"AI 调用失败：{str(e)[:300]}"


def query_weather(city: str, days: int = 7) -> str:
    """Generate weather forecast for a destination."""
    prompt = (
        f"请基于常识和气候模式，为{city}生成一个未来{days}天的天气预报。"
        f"包括每日气温范围、天气状况、降水概率、穿衣建议。"
        f"用中文输出，格式清晰美观。如果该城市不存在，请友好提示。"
    )
    return ask_deepseek(
        "你是专业的旅游天气顾问，基于地理气候常识给出合理预报。",
        prompt,
        temperature=0.5,
    )


def estimate_budget(city: str, days: int, people: int, budget: int = 3000) -> str:
    """Plan travel within a given budget."""
    per_person = budget // max(people, 1)
    prompt = (
        f"目的地：{city}，天数：{days}天，人数：{people}人，总预算：{budget}元（人均{per_person}元）。\n"
        f"请根据这个预算金额，规划合理的旅行方案。\n"
        f"包括：\n"
        f"1. 预算分配表：交通、住宿（推荐具体档次和大致价格）、餐饮、门票、购物和其他\n"
        f"2. 每日游玩路线推荐（适合这个预算的景点和活动）\n"
        f"3. 省钱小贴士（如何在预算内获得最佳体验）\n"
        f"4. 如果预算偏紧或充裕，给出调整建议\n"
        f"用中文 Markdown 表格输出预算分配，让用户一目了然。"
    )
    return ask_deepseek(
        "你是旅行预算规划师，根据用户给出的具体预算金额，精打细算规划最佳方案。"
        "必须用表格展示费用明细，金额单位用人民币元。",
        prompt,
        temperature=0.5,
    )


def generate_packing_list(city: str, days: int, season: str = "春季") -> str:
    """Generate packing checklist."""
    prompt = (
        f"目的地：{city}，天数：{days}天，季节：{season}。"
        f"请生成一份详细的行李打包清单，分类为：衣物、洗漱用品、电子设备、"
        f"证件财物、药品急救、其他。每项简要说明理由。用中文输出。"
    )
    return ask_deepseek(
        "你是旅行准备专家，根据目的地和季节给出实用打包建议。",
        prompt,
        temperature=0.6,
    )


def plan_itinerary(city: str, days: int, interests: str = "综合") -> str:
    """Generate daily itinerary."""
    prompt = (
        f"目的地：{city}，天数：{days}天，兴趣偏好：{interests}。"
        f"请规划每日游玩路线，每天包括：上午行程、午餐推荐、下午行程、"
        f"晚餐推荐、晚间活动。考虑景点距离和交通时间，避免过于紧凑。"
        f"用中文输出，格式为第X天：...。"
    )
    return ask_deepseek(
        "你是资深旅行规划师，设计合理且有趣的每日行程。",
        prompt,
        temperature=0.7,
    )


def food_radar(city: str, cuisine: str = "") -> str:
    """Recommend local food and restaurants."""
    extra = f"特别推荐{cuisine}类美食。" if cuisine else "推荐各类当地特色美食。"
    prompt = (
        f"目的地：{city}。{extra}"
        f"请推荐当地必吃的美食和代表菜品，包括：早餐、午餐/正餐、"
        f"小吃夜宵、甜品饮品。每种推荐说明特色和大致价位。用中文输出。"
    )
    return ask_deepseek(
        "你是美食探店达人，熟悉各地美食文化，推荐正宗地道的美味。",
        prompt,
        temperature=0.7,
    )


def rag_query(question: str, context: str = "") -> str:
    """Answer questions based on knowledge base context."""
    system = (
        "你是旅游知识问答助手。基于提供的文档内容回答问题。"
        "如果文档中没有相关信息，请诚实告知并给出一般性建议。"
    )
    if context:
        prompt = f"文档内容：\n{context[:3000]}\n\n问题：{question}"
    else:
        prompt = f"问题：{question}\n（知识库为空，基于常识回答）"
    return ask_deepseek(system, prompt, temperature=0.5)
