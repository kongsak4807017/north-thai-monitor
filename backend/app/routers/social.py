from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime
from ..database import get_db, SocialMediaPost, Source, WatchlistPage, NewsItem
from ..config import get_settings
from loguru import logger

router = APIRouter(prefix="/social", tags=["Social Media"])

@router.get("/feed")
async def get_social_feed(
    limit: int = 50,
    sort_by: str = "time",  # "time" or "impact"
    watchlist_only: bool = False,  # ถ้า False จะแสดงทั้ง Watchlist + RSS News
    db: Session = Depends(get_db)
):
    """
    SOCIAL PULSE: แสดงข้อมูลจาก Facebook Watchlist + RSS News
    
    Parameters:
        limit: Maximum number of posts to return
        sort_by: Sort by "time" (newest) or "impact" (most engagement)
        watchlist_only: ถ้า True จะกรองเฉพาะ posts จาก watchlist pages
    """
    
    # 1. ดึงข้อมูลจาก SocialMediaPost (Facebook Watchlist)
    query = db.query(SocialMediaPost)
    
    if watchlist_only:
        watchlist_pages = db.query(WatchlistPage).filter(WatchlistPage.is_active == True).all()
        watchlist_names = [p.page_name for p in watchlist_pages]
        if watchlist_names:
            query = query.filter(SocialMediaPost.author.in_(watchlist_names))
    
    # Sort
    if sort_by == "impact":
        query = query.order_by(desc(SocialMediaPost.likes))
    else:
        query = query.order_by(desc(SocialMediaPost.posted_at))
    
    posts = query.limit(limit).all()
    
    # 2. ถ้าไม่มีข้อมูลจาก Watchlist ให้ดึงจาก RSS News แทน
    if not posts:
        logger.info("No Facebook watchlist data, falling back to RSS news")
        news_items = db.query(NewsItem).order_by(desc(NewsItem.published_at)).limit(limit).all()
        
        return [{
            "id": f"news_{n.id}",
            "platform": n.source_type or "rss",
            "author": n.source or "News",
            "content": n.title or n.content or "",
            "url": n.url,
            "likes": n.share_count or 0,
            "shares": n.share_count or 0,
            "comments": 0,
            "province": n.province,
            "category": n.category,
            "posted_at": n.published_at.isoformat() if n.published_at else None,
            "time_ago": format_time_ago(n.published_at)
        } for n in news_items]

    return [{
        "id": p.id,
        "platform": p.platform,
        "author": p.author,
        "content": p.content,
        "url": p.url,
        "likes": p.likes or 0,
        "shares": p.shares or 0,
        "comments": p.comments or 0,
        "province": p.province,
        "category": p.category,
        "posted_at": p.posted_at.isoformat() if p.posted_at else None,
        "time_ago": format_time_ago(p.posted_at)
    } for p in posts]


@router.get("/watchlist/status")
async def get_watchlist_status(db: Session = Depends(get_db)):
    """
    ดูสถานะ Watchlist และจำนวน posts ที่ scrape มาได้
    """
    watchlist = db.query(WatchlistPage).all()
    active_pages = [p for p in watchlist if p.is_active]
    
    # นับจำนวน posts ที่มีในระบบตาม watchlist
    watchlist_names = [p.page_name for p in active_pages]
    posts_count = db.query(SocialMediaPost).filter(
        SocialMediaPost.author.in_(watchlist_names)
    ).count() if watchlist_names else 0
    
    return {
        "total_pages": len(watchlist),
        "active_pages": len(active_pages),
        "posts_in_db": posts_count,
        "pages": [{
            "id": p.id,
            "page_name": p.page_name,
            "page_id": p.page_id,
            "category": p.category,
            "is_active": p.is_active,
            "last_sync": p.last_sync_time.isoformat() if p.last_sync_time else None
        } for p in watchlist]
    }

def format_time_ago(dt: datetime) -> str:
    if not dt: return "RECENT"
    if dt.tzinfo: dt = dt.replace(tzinfo=None)
    diff = datetime.utcnow() - dt
    seconds = diff.total_seconds()
    if seconds < 3600: return f"{int(seconds/60)}M AGO"
    if seconds < 86400: return f"{int(seconds/3600)}H AGO"
    return dt.strftime("%d %b")


@router.post("/scrape/facebook")
async def scrape_facebook_page(
    page_name: str,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """
    🕷️ Web Scraping: ดึงข้อมูลจาก Facebook Page โดยตรง
    ไม่ต้องใช้ Facebook Access Token
    """
    try:
        from ..services.facebook_web_scraper import FacebookWebScraper
        
        async with FacebookWebScraper(headless=True) as scraper:
            posts = await scraper.get_page_posts(page_name, limit=limit)
            
            if not posts:
                return {
                    "status": "warning",
                    "message": f"No posts found for page '{page_name}'. Page might be private or require login.",
                    "posts": []
                }
            
            return {
                "status": "success",
                "page": page_name,
                "count": len(posts),
                "method": "web_scraping",
                "posts": posts
            }
            
    except ImportError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Web scraper not available. Install playwright: pip install playwright. Error: {e}"
        )
    except Exception as e:
        logger.error(f"Facebook scraping error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Scraping failed: {str(e)}"
        )


@router.get("/scrape/status")
async def get_scraper_status():
    """📊 ตรวจสอบสถานะของ Facebook Web Scraper"""
    try:
        from ..services.facebook_web_scraper import WEB_SCRAPER_AVAILABLE, FacebookWebScraper
        from ..services.facebook_service import FacebookService
        
        settings = get_settings()
        
        return {
            "status": "active",
            "scrapers": {
                "web_scraper": {
                    "available": WEB_SCRAPER_AVAILABLE,
                    "type": "Playwright (Chromium)",
                    "description": "Scrape public Facebook pages without API token"
                },
                "graph_api": {
                    "available": bool(settings.FACEBOOK_ACCESS_TOKEN),
                    "type": "Facebook Graph API v19.0",
                    "description": "Official API (requires access token)"
                }
            },
            "default_mode": "web_scraper" if WEB_SCRAPER_AVAILABLE else "graph_api",
            "note": "Web scraper is used as primary source when API token is not available"
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
