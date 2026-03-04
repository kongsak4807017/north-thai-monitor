from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from datetime import datetime, timedelta

from ..database import get_db, NewsItem
from ..models.schemas import NewsItemResponse

router = APIRouter(prefix="/news", tags=["News"])


@router.get("/", response_model=List[NewsItemResponse])
async def get_news(
    province: Optional[str] = Query(None, description="Filter by province code"),
    category: Optional[str] = Query(None, description="Filter by category"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    source_type: Optional[str] = Query(None, description="Filter by source type (rss, facebook, twitter, youtube, tiktok)"),
    search: Optional[str] = Query(None, description="Search in title"),
    days: int = Query(7, description="Number of days to look back"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get news items with optional filters"""
    query = db.query(NewsItem)
    
    # Apply filters
    if province:
        query = query.filter(NewsItem.province == province)
    if category:
        query = query.filter(NewsItem.category == category)
    if severity:
        query = query.filter(NewsItem.severity == severity)
    if source_type:
        query = query.filter(NewsItem.source_type == source_type)
    if search:
        query = query.filter(NewsItem.title.contains(search))
    
    # Time filter
    cutoff = datetime.utcnow() - timedelta(days=days)
    query = query.filter(NewsItem.published_at >= cutoff)
    
    # Order by published date
    query = query.order_by(desc(NewsItem.published_at))
    
    # Apply pagination
    items = query.offset(offset).limit(limit).all()
    
    return items


@router.get("/latest", response_model=List[NewsItemResponse])
async def get_latest_news(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get latest news across all sources"""
    items = db.query(NewsItem)\
        .order_by(desc(NewsItem.published_at))\
        .limit(limit)\
        .all()
    return items


@router.get("/by-province/{province}", response_model=List[NewsItemResponse])
async def get_news_by_province(
    province: str,
    days: int = Query(7, ge=1, le=30),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get news for a specific province"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    items = db.query(NewsItem)\
        .filter(NewsItem.province == province)\
        .filter(NewsItem.published_at >= cutoff)\
        .order_by(desc(NewsItem.published_at))\
        .limit(limit)\
        .all()
    
    return items


@router.get("/map-markers")
async def get_map_markers(
    province: Optional[str] = None,
    category: Optional[str] = None,
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db)
):
    """Get news markers for map display"""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    
    query = db.query(NewsItem).filter(
        NewsItem.published_at >= cutoff,
        NewsItem.latitude.isnot(None),
        NewsItem.longitude.isnot(None)
    )
    
    if province:
        query = query.filter(NewsItem.province == province)
    if category:
        query = query.filter(NewsItem.category == category)
    
    items = query.all()
    
    markers = []
    for item in items:
        markers.append({
            "id": item.id,
            "type": "news",
            "lat": item.latitude,
            "lng": item.longitude,
            "title": item.title,
            "severity": item.severity,
            "category": item.category,
            "province": item.province,
            "timestamp": item.published_at.isoformat() if item.published_at else None
        })
    
    return markers


@router.get("/search")
async def search_news(
    q: str = Query(..., min_length=2, description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search news by keyword"""
    items = db.query(NewsItem)\
        .filter(
            NewsItem.title.contains(q) | 
            NewsItem.content.contains(q)
        )\
        .order_by(desc(NewsItem.published_at))\
        .limit(limit)\
        .all()
    
    return items


@router.get("/{news_id}", response_model=NewsItemResponse)
async def get_news_detail(news_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific news item"""
    item = db.query(NewsItem).filter(NewsItem.id == news_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="News item not found")
    return item
