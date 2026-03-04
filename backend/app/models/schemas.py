from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any


class NewsItemResponse(BaseModel):
    id: int
    title: str
    content: Optional[str]
    summary: Optional[str]
    url: str
    source: str
    source_type: str
    province: Optional[str]
    category: Optional[str]
    severity: str
    latitude: Optional[float]
    longitude: Optional[float]
    location_name: Optional[str]
    published_at: Optional[datetime]
    image_url: Optional[str]
    video_url: Optional[str]
    engagement_score: Optional[int] = 0
    share_count: Optional[int] = 0
    keywords: Optional[List[str]]
    sentiment: Optional[str]
    
    class Config:
        from_attributes = True


class AlertResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    alert_type: str
    severity: str
    province: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    related_news_ids: Optional[List[int]]
    
    class Config:
        from_attributes = True


class ProvinceResponse(BaseModel):
    code: str
    name: str
    name_en: str
    lat: float
    lng: float
    news_count: int
    alert_count: int
    latest_update: Optional[datetime]


class StatsResponse(BaseModel):
    total_news: int
    total_alerts: int
    active_alerts: int
    news_by_province: Dict[str, int]
    news_by_category: Dict[str, int]
    news_by_severity: Dict[str, int]
    latest_news: List[NewsItemResponse]
    trending_keywords: List[Dict[str, Any]]


class SocialPostResponse(BaseModel):
    id: int
    platform: str
    author: str
    content: str
    url: str
    likes: int
    shares: int
    comments: int
    views: int
    province: Optional[str]
    category: Optional[str]
    posted_at: datetime
    
    class Config:
        from_attributes = True


class MapMarker(BaseModel):
    id: int
    type: str  # news, alert
    lat: float
    lng: float
    title: str
    severity: str
    category: str
    province: str
    timestamp: datetime
