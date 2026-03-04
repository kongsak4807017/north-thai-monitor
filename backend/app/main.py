from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
import asyncio
from loguru import logger
import sys
import os
from datetime import datetime
from sqlalchemy import desc

from .config import get_settings
from .database import init_db, SessionLocal, NewsItem, SocialMediaPost, Source, WatchlistPage, Webcam
from .services.memory_log import get_memory_log, log_crawl

# Configure logging
logger.remove()
logger.add("../logs/app.log", rotation="500 MB", level="DEBUG")

settings = get_settings()

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

crawler_task = None

async def crawl_and_store():
    """GROUND TRUTH PIPELINE: RSS & FB Watchlist Summarization"""
    db = SessionLocal()
    memory_log = get_memory_log()
    
    try:
        # 1. RSS Crawl
        rss_start = datetime.utcnow()
        from .services.rss_crawler import RSSCrawler
        rss_crawler = RSSCrawler()
        rss_news = await rss_crawler.crawl_all()
        
        # Group by source for logging
        sources = {}
        for item in rss_news:
            source_name = item.get("source", "unknown")
            if source_name not in sources:
                sources[source_name] = []
            sources[source_name].append(item)
        
        # Log each source
        for source_name, items in sources.items():
            log_crawl(
                source_type="rss",
                source_name=source_name,
                posts=[{"title": i["title"], "url": i["url"]} for i in items[:5]],  # Log 5 items
                status="success",
                message=f"RSS Crawl: {len(items)} articles from {source_name}",
                duration_ms=None  # Will calculate per source if needed
            )
        
        # Store to DB - only with exact location
        location_count = 0
        no_location_count = 0
        
        for item in rss_news:
            try:
                existing = db.query(NewsItem).filter(NewsItem.url == item["url"]).first()
                if existing: continue
                
                loc = item.get("location", {}) or {}
                
                # Only save to map if has exact location
                if loc.get("lat") and loc.get("lng"):
                    location_count += 1
                    logger.info(f"[Map] Marker added: {item['title'][:50]}... at {loc.get('province')}")
                else:
                    no_location_count += 1
                    logger.debug(f"[Map] No marker: {item['title'][:50]}... (no exact location)")
                
                db.add(NewsItem(
                    title=item["title"], content=item.get("content", ""), url=item["url"],
                    source=item["source"], source_type="rss",
                    province=loc.get("province") or (item["provinces"][0] if item.get("provinces") else "national"),
                    category=item.get("category", "general"), severity=item.get("severity", "low"),
                    latitude=loc.get("lat"), longitude=loc.get("lng"),
                    location_name=loc.get("name"),
                    published_at=item.get("published_at")
                ))
            except Exception as e: 
                logger.error(f"News Store Error: {e}")
        
        logger.info(f"[RSS] Markers: {location_count} with location, {no_location_count} without location")
        
        # Log overall RSS crawl
        rss_duration = (datetime.utcnow() - rss_start).total_seconds() * 1000
        log_crawl(
            source_type="rss",
            source_name="total",
            posts=[],
            status="success",
            message=f"RSS Total: {len(rss_news)} articles from {len(sources)} sources",
            duration_ms=rss_duration
        )
        
        db.commit()

        # 2. Facebook Watchlist Sync (THE REAL SOURCE FOR SOCIAL PULSE)
        # ใช้ Web Scraper เป็นหลัก (ไม่ต้องใช้ Access Token)
        from .services.facebook_service import FacebookService
        from .services.ai_location_extractor import EnhancedLocationExtractor
        
        fb_service = FacebookService(
            use_web_scraper=True,  # เปิดใช้ Web Scraper
            use_graph_api=bool(settings.FACEBOOK_ACCESS_TOKEN)  # ใช้ API ถ้ามี Token
        )
        location_extractor = EnhancedLocationExtractor()
        watchlist = db.query(WatchlistPage).filter(WatchlistPage.is_active == True).all()
        
        # Clear old pulse to ensure ONLY Watchlist items are shown
        db.query(SocialMediaPost).delete()
        
        social_count = 0
        fb_with_location = 0
        
        for page in watchlist:
            try:
                # Fetch ACTUAL feed using async method
                posts = await fb_service.get_page_posts_async(page.page_id, limit=5)
                
                for p in posts:
                    content = p.get("content", "").strip()
                    if not content:
                        continue
                    
                    # AI Location Extraction for Facebook posts
                    loc_data = p.get("location", {})
                    province = page.category  # Default from watchlist category
                    lat = None
                    lng = None
                    
                    if loc_data and loc_data.get("lat"):
                        # Scraper found explicit location
                        province = loc_data.get("province", page.category)
                        lat = loc_data.get("lat")
                        lng = loc_data.get("lng")
                        fb_with_location += 1
                        logger.info(f"[FB Map] Marker added: {page.page_name} at {province}")
                    else:
                        # Use AI to extract from content (Area level precision for Social)
                        best_loc = location_extractor.get_best_location(content, precision='area')
                        if best_loc:
                            province = best_loc.get('province', province)
                            lat = best_loc['lat']
                            lng = best_loc['lng']
                            fb_with_location += 1
                            logger.info(f"[FB Map] AI Extracted Marker: {best_loc['name']} at {province}")
                        else:
                            logger.debug(f"[FB Map] No marker for: {page.page_name} - {content[:50]}...")
                    
                    # เก็บ content เต็มๆ (ไม่ตัด) เพื่อให้แสดงผลได้เต็มที่
                    db.add(SocialMediaPost(
                        platform="facebook", post_id=p["post_id"],
                        author=page.page_name, content=content, url=p["url"],
                        likes=p.get("interactions", 0),
                        shares=p.get("shares", 0),
                        comments=p.get("comments", 0),
                        province=province,
                        latitude=lat, longitude=lng,
                        posted_at=datetime.utcnow()
                    ))
                    social_count += 1
            except Exception as e:
                logger.error(f"Watchlist Sync Error ({page.page_name}): {e}")
        
        db.commit()
        logger.info(f"Intelligence Sync Completed. Added {social_count} social pulse items ({fb_with_location} with exact location).")

        # 3. YouTube LIVE Streams Crawl
        try:
            from .services.youtube_service import YouTubeService
            yt_service = YouTubeService()
            yt_start = datetime.utcnow()
            live_streams = yt_service.search_live_streams()
            
            live_count = 0
            for stream in live_streams:
                # Remove old webcam if exists to avoid duplicates (based on channel)
                existing_cam = db.query(Webcam).filter(Webcam.name.like(f"%{stream['channel_title']}%")).first()
                if existing_cam:
                    existing_cam.url = stream["url"]
                    existing_cam.is_active = True
                    logger.info(f"[Live Cam] Updated existing LIVE for {stream['channel_title']}")
                else:
                    # Determine coordinates roughly based on province mapping
                    lat, lng = 18.7883, 98.9853 # Default center (North)
                    if stream.get("province") == "chiangmai": lat, lng = 18.7883, 98.9853
                    elif stream.get("province") == "chiangrai": lat, lng = 19.9105, 99.8406
                    elif stream.get("province") == "phayao": lat, lng = 19.1666, 99.8970
                    
                    new_cam = Webcam(
                        name=f"LIVE: {stream['channel_title']}",
                        url=stream["url"],
                        lat=lat, lng=lng,
                        zone=stream.get("province", "north"),
                        category="news_live",
                        is_active=True
                    )
                    db.add(new_cam)
                    logger.info(f"[Live Cam] Auto-added NEW LIVE stream for {stream['channel_title']}")
                live_count += 1
            
            db.commit()
            
            # Log YouTube LIVE crawl
            yt_duration = (datetime.utcnow() - yt_start).total_seconds() * 1000
            log_crawl(
                source_type="youtube_live",
                source_name="YouTube News Channels",
                posts=[],
                status="success",
                message=f"YouTube LIVE: Found {live_count} active live streams",
                duration_ms=yt_duration
            )
        except Exception as e:
            logger.error(f"YouTube LIVE Sync Error: {e}")

    except Exception as e:
        logger.error(f"Pipeline Error: {e}")
        db.rollback()
    finally: db.close()

async def crawler_scheduler():
    await crawl_and_store()
    while True:
        await asyncio.sleep(settings.CRAWLER_INTERVAL_MINUTES * 60)
        await crawl_and_store()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    global crawler_task
    crawler_task = asyncio.create_task(crawler_scheduler())
    yield
    if crawler_task: crawler_task.cancel()

app = FastAPI(title="Intelligence Command Center", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

from .routers import news_router, alerts_router, stats_router, social_router, settings_router, logs_router
app.include_router(news_router, prefix=settings.API_PREFIX)
app.include_router(alerts_router, prefix=settings.API_PREFIX)
app.include_router(stats_router, prefix=settings.API_PREFIX)
app.include_router(social_router, prefix=settings.API_PREFIX)
app.include_router(settings_router, prefix=settings.API_PREFIX)
app.include_router(logs_router, prefix=settings.API_PREFIX)

@app.get("/")
async def root(): return RedirectResponse(url="/static/index.html")

@app.post("/api/v1/crawl/trigger")
async def trigger_crawl(background_tasks: BackgroundTasks):
    background_tasks.add_task(crawl_and_store)
    return {"message": "Sync Triggered"}

if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
