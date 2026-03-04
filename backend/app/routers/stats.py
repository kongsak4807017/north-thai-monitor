from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Dict, List
from datetime import datetime, timedelta

from ..database import get_db, NewsItem, Alert
from ..models.schemas import NewsItemResponse, StatsResponse

router = APIRouter(prefix="/stats", tags=["Statistics"])


@router.get("/summary")
async def get_stats_summary(db: Session = Depends(get_db)):
    """Get simplified summary stats for HUD dashboard"""
    total_news = db.query(NewsItem).count()
    critical_news = db.query(NewsItem).filter(NewsItem.severity == "critical").count()
    active_alerts = db.query(Alert).filter(Alert.is_active == True).count()
    
    return {
        "total_news": total_news,
        "news_by_severity": {
            "critical": critical_news
        },
        "active_alerts": active_alerts
    }


@router.get("/dashboard", response_model=StatsResponse)
async def get_dashboard_stats(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get comprehensive dashboard statistics"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    # Total counts
    total_news = db.query(NewsItem).filter(NewsItem.crawled_at >= cutoff).count()
    total_alerts = db.query(Alert).filter(Alert.created_at >= cutoff).count()
    active_alerts = db.query(Alert).filter(Alert.is_active == True).count()
    
    # News by province
    province_stats = db.query(
        NewsItem.province,
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.crawled_at >= cutoff
    ).group_by(NewsItem.province).all()
    
    news_by_province = {p.province or "unknown": p.count for p in province_stats}
    
    # News by category
    category_stats = db.query(
        NewsItem.category,
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.crawled_at >= cutoff
    ).group_by(NewsItem.category).all()
    
    news_by_category = {c.category or "general": c.count for c in category_stats}
    
    # News by severity
    severity_stats = db.query(
        NewsItem.severity,
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.crawled_at >= cutoff
    ).group_by(NewsItem.severity).all()
    
    news_by_severity = {s.severity: s.count for s in severity_stats}
    
    # Latest news
    latest_news = db.query(NewsItem)\
        .order_by(desc(NewsItem.published_at))\
        .limit(10)\
        .all()
    
    # Trending keywords (simplified)
    trending = get_trending_keywords(db, cutoff)
    
    return {
        "total_news": total_news,
        "total_alerts": total_alerts,
        "active_alerts": active_alerts,
        "news_by_province": news_by_province,
        "news_by_category": news_by_category,
        "news_by_severity": news_by_severity,
        "latest_news": latest_news,
        "trending_keywords": trending
    }


def get_trending_keywords(db: Session, cutoff: datetime, limit: int = 10) -> List[Dict]:
    """Extract trending keywords from recent news"""
    # Get recent news titles
    news_items = db.query(NewsItem.title).filter(
        NewsItem.crawled_at >= cutoff
    ).limit(100).all()
    
    # Simple keyword extraction
    keywords = {}
    common_words = ["ใน", "ที่", "ของ", "และ", "แจ้ง", "ล่าสุด", "อ่าน", "ต่อ", "ที่", "มี", "ได้"]
    
    for item in news_items:
        title = item.title
        words = title.split()
        for word in words:
            word = word.strip("!?,.")
            if len(word) > 3 and word not in common_words:
                keywords[word] = keywords.get(word, 0) + 1
    
    # Sort and return top keywords
    sorted_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
    return [{"word": k, "count": v} for k, v in sorted_keywords[:limit]]


@router.get("/by-province/{province}")
async def get_province_stats(
    province: str,
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get statistics for a specific province"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    # News count
    news_count = db.query(NewsItem).filter(
        NewsItem.province == province,
        NewsItem.crawled_at >= cutoff
    ).count()
    
    # Alert count
    alert_count = db.query(Alert).filter(
        Alert.province == province,
        Alert.created_at >= cutoff
    ).count()
    
    # By category
    category_stats = db.query(
        NewsItem.category,
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.province == province,
        NewsItem.crawled_at >= cutoff
    ).group_by(NewsItem.category).all()
    
    # By severity
    severity_stats = db.query(
        NewsItem.severity,
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.province == province,
        NewsItem.crawled_at >= cutoff
    ).group_by(NewsItem.severity).all()
    
    # Latest update
    latest = db.query(NewsItem).filter(
        NewsItem.province == province
    ).order_by(desc(NewsItem.published_at)).first()
    
    return {
        "province": province,
        "news_count": news_count,
        "alert_count": alert_count,
        "by_category": {c.category or "general": c.count for c in category_stats},
        "by_severity": {s.severity: s.count for s in severity_stats},
        "latest_update": latest.published_at if latest else None
    }


@router.get("/timeline")
async def get_news_timeline(
    province: Optional[str] = None,
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get news timeline by day"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    query = db.query(
        func.date(NewsItem.published_at).label("date"),
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.published_at >= cutoff
    )
    
    if province:
        query = query.filter(NewsItem.province == province)
    
    timeline = query.group_by(
        func.date(NewsItem.published_at)
    ).order_by("date").all()
    
    return [
        {"date": str(t.date), "count": t.count}
        for t in timeline
    ]


@router.get("/sources")
async def get_source_stats(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Get statistics by news source"""
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    source_stats = db.query(
        NewsItem.source,
        NewsItem.source_type,
        func.count(NewsItem.id).label("count")
    ).filter(
        NewsItem.crawled_at >= cutoff
    ).group_by(
        NewsItem.source,
        NewsItem.source_type
    ).order_by(desc("count")).all()
    
    return [
        {
            "source": s.source,
            "type": s.source_type,
            "count": s.count
        }
        for s in source_stats
    ]
