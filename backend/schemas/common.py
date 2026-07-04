from pydantic import BaseModel


class CityResponse(BaseModel):
    id: int
    name: str
    country: str = "中国"
    province: str = ""
    region: str = ""
    subregion: str = ""
    description: str = ""
    image_url: str = ""
    lat: float = 0.0
    lng: float = 0.0

    class Config:
        from_attributes = True


class CityCreate(BaseModel):
    name: str
    country: str = "中国"
    province: str = ""
    region: str = ""
    subregion: str = ""
    description: str = ""
    image_url: str = ""
    lat: float = 0.0
    lng: float = 0.0


class AttractionResponse(BaseModel):
    id: int
    name: str
    city_id: int
    description: str = ""
    image_url: str = ""
    address: str = ""
    lat: float = 0.0
    lng: float = 0.0
    rating: float = 4.0
    price: str = "免费"
    open_time: str = ""

    class Config:
        from_attributes = True


class RestaurantResponse(BaseModel):
    id: int
    name: str
    city_id: int
    cuisine: str = ""
    description: str = ""
    image_url: str = ""
    address: str = ""
    rating: float = 4.0
    avg_price: str = ""

    class Config:
        from_attributes = True


class TravelNoteResponse(BaseModel):
    id: int
    user_id: int
    username: str = ""
    avatar_url: str = ""
    title: str
    content: str
    city: str = ""
    image_urls: str = "[]"
    video_urls: str = "[]"
    rating: int = 0
    likes_count: int = 0
    status: str = "published"
    is_liked: bool = False
    is_favorited: bool = False
    created_at: str = ""

    class Config:
        from_attributes = True


class TravelNoteCreate(BaseModel):
    title: str
    content: str
    city: str = ""
    image_urls: str = "[]"
    video_urls: str = "[]"
    rating: int = 0
    status: str = "published"  # draft / published


class TravelNoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    city: str | None = None
    image_urls: str | None = None
    video_urls: str | None = None
    rating: int | None = None
    status: str | None = None


class CommentCreate(BaseModel):
    content: str
    image_urls: str = "[]"
    parent_id: int | None = None
    reply_to_user_id: int | None = None


class CommentResponse(BaseModel):
    id: int
    user_id: int
    username: str = ""
    avatar_url: str = ""
    content: str
    image_urls: str = "[]"
    parent_id: int | None = None
    reply_to_user_id: int | None = None
    reply_to_username: str = ""
    created_at: str = ""

    class Config:
        from_attributes = True


class FavoriteResponse(BaseModel):
    id: int
    item_type: str
    item_id: int
    created_at: str = ""

    class Config:
        from_attributes = True


class KnowledgeDocResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    uploaded_at: str = ""

    class Config:
        from_attributes = True


class AIQueryRequest(BaseModel):
    question: str


class AIResponse(BaseModel):
    answer: str
