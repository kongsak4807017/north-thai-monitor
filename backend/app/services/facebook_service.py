import requests
import asyncio
from datetime import datetime
from typing import List, Dict, Optional
from loguru import logger
from ..config import get_settings

# Import web scraper
try:
    from .facebook_web_scraper import FacebookWebScraper, FacebookScraperManager, WEB_SCRAPER_AVAILABLE
except ImportError:
    WEB_SCRAPER_AVAILABLE = False
    logger.warning("Facebook Web Scraper not available. Install playwright: pip install playwright")

# Import memory log
from .memory_log import log_crawl, timed_crawl_log

# Import AI Location Extractor
try:
    from .ai_location_extractor import EnhancedLocationExtractor
    AI_LOCATION_AVAILABLE = True
except ImportError:
    AI_LOCATION_AVAILABLE = False
    logger.warning("AI Location Extractor not available")


class FacebookService:
    """
    Facebook Service - รองรับทั้ง Graph API และ Web Scraping
    
    Usage:
        # Graph API mode (ต้องมี Access Token)
        fb = FacebookService()
        
        # Web Scraping mode (ไม่ต้องใช้ Token)
        fb = FacebookService(use_web_scraper=True)
        
        # Hybrid mode (ลอง API ก่อน ถ้าไม่ได้ให้ใช้ Scraper)
        fb = FacebookService(use_web_scraper=True, use_graph_api=True)
        
        # Async mode (สำหรับใช้ใน async context)
        posts = await fb.get_page_posts_async("page_name", limit=10)
    """
    
    def __init__(self, token: Optional[str] = None, use_web_scraper: bool = True, use_graph_api: bool = False):
        settings = get_settings()
        self.token = token or settings.FACEBOOK_ACCESS_TOKEN
        self.use_web_scraper = use_web_scraper
        self.use_graph_api = use_graph_api or bool(self.token)
        self.base_url = "https://graph.facebook.com/v19.0"
        self.session = requests.Session()
        self._scraper_manager = None

    def get_page_metadata(self, page_id: str) -> Optional[Dict]:
        """Fetch real page name and link from Graph API"""
        if not self.token:
            logger.error("Graph API: Missing Access Token")
            return None
            
        try:
            url = f"{self.base_url}/{page_id}"
            params = {
                "fields": "name,link,about,fan_count",
                "access_token": self.token
            }
            res = self.session.get(url, params=params, timeout=10)
            if res.status_code == 200:
                data = res.json()
                logger.info(f"Graph API: Verified page -> {data['name']}")
                return data
            else:
                logger.error(f"Graph API Error: {res.text}")
                return None
        except Exception as e:
            logger.error(f"Facebook Service Metadata Error: {e}")
            return None

    def get_page_posts(self, page_id: str, threshold: int = 10, limit: int = 5) -> List[Dict]:
        """
        Fetch posts from Facebook page (Synchronous version)
        ลองใช้ Graph API ก่อน (ถ้ามี token) ถ้าไม่ได้ให้ใช้ Web Scraper
        """
        posts = []
        
        # Try Graph API first if enabled and token exists
        if self.use_graph_api and self.token:
            try:
                posts = self._get_posts_via_api(page_id, threshold, limit)
                if posts:
                    logger.info(f"Got {len(posts)} posts via Graph API")
                    return posts
            except Exception as e:
                logger.warning(f"Graph API failed, trying web scraper: {e}")
        
        # Fallback to Web Scraper - check if we're in an event loop
        if self.use_web_scraper and WEB_SCRAPER_AVAILABLE:
            try:
                # Check if we're already in an async context
                try:
                    loop = asyncio.get_running_loop()
                    # We're in an async context, can't use asyncio.run()
                    logger.warning("Cannot use sync scraper in async context. Use get_page_posts_async() instead.")
                    return []
                except RuntimeError:
                    # No event loop running, safe to use asyncio.run()
                    posts = asyncio.run(self._get_posts_via_scraper(page_id, limit))
                    # Apply threshold filter
                    posts = [p for p in posts if p.get("interactions", 0) >= threshold]
                    if posts:
                        logger.info(f"Got {len(posts)} posts via Web Scraper")
                    return posts
            except Exception as e:
                logger.error(f"Web Scraper also failed: {e}")
        
        return posts
    
    async def get_page_posts_async(self, page_id: str, threshold: int = 10, limit: int = 5) -> List[Dict]:
        """
        Fetch posts from Facebook page (Asynchronous version)
        ใช้ใน async context เช่นใน main.py crawler
        มีการบันทึก Log อัตโนมัติ
        """
        posts = []
        start_time = datetime.utcnow()
        status = "success"
        message = ""
        error_details = None
        
        try:
            # Try Graph API first if enabled and token exists
            if self.use_graph_api and self.token:
                try:
                    posts = self._get_posts_via_api(page_id, threshold, limit)
                    if posts:
                        message = f"Got {len(posts)} posts via Graph API"
                        logger.info(message)
                except Exception as e:
                    logger.warning(f"Graph API failed, trying web scraper: {e}")
                    error_details = str(e)
            
            # Fallback to Web Scraper
            if not posts and self.use_web_scraper and WEB_SCRAPER_AVAILABLE:
                try:
                    posts = await self._get_posts_via_scraper(page_id, limit)
                    # Apply threshold filter
                    posts = [p for p in posts if p.get("interactions", 0) >= threshold]
                    if posts:
                        message = f"Got {len(posts)} posts via Web Scraper"
                        logger.info(message)
                    else:
                        message = "No posts found via Web Scraper"
                        status = "warning"
                except Exception as e:
                    logger.error(f"Web Scraper failed: {e}")
                    status = "error"
                    error_details = str(e)
            
            if not posts and not error_details:
                status = "warning"
                message = "No posts retrieved from any source"
                
        except Exception as e:
            status = "error"
            message = f"Unexpected error: {e}"
            error_details = str(e)
            logger.error(message)
        
        # Calculate duration
        duration_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        # Log to memory
        log_crawl(
            source_type="facebook",
            source_name=page_id,
            posts=posts,
            status=status,
            message=message or f"Crawled {len(posts)} posts from {page_id}",
            error_details=error_details,
            duration_ms=duration_ms
        )
        
        return posts
    
    def _get_posts_via_api(self, page_id: str, threshold: int, limit: int) -> List[Dict]:
        """Internal: Fetch posts via Graph API"""
        url = f"{self.base_url}/{page_id}/posts"
        params = {
            "fields": "id,message,created_time,permalink_url,shares,likes.summary(true)",
            "limit": limit,
            "access_token": self.token
        }
        res = self.session.get(url, params=params, timeout=15)
        
        if res.status_code == 200:
            data = res.json().get("data", [])
            posts = []
            for p in data:
                shares = p.get("shares", {}).get("count", 0)
                likes = p.get("likes", {}).get("summary", {}).get("total_count", 0)
                
                if (shares + likes / 10) >= threshold:
                    posts.append({
                        "post_id": p["id"],
                        "content": p.get("message", ""),
                        "url": p.get("permalink_url"),
                        "posted_at": p["created_time"],
                        "interactions": shares + likes,
                        "platform": "facebook"
                    })
            return posts
        return []
    
    async def _get_posts_via_scraper(self, page_id: str, limit: int) -> List[Dict]:
        """Internal: Fetch posts via Web Scraper using ThreadPool"""
        loop = asyncio.get_event_loop()
        scraper = FacebookWebScraper(headless=True)
        posts = await loop.run_in_executor(None, scraper.get_page_posts, page_id, limit)
        
        # Process posts with AI Location Extractor
        return self._process_posts_with_location(posts)
    
    def _process_posts_with_location(self, posts: List[Dict]) -> List[Dict]:
        """
        Process posts with Advanced AI Location Extractor
        Add location data only if AI can determine specific location
        """
        if not AI_LOCATION_AVAILABLE:
            return posts
        
        processed_posts = []
        extractor = EnhancedLocationExtractor()
        
        for post in posts:
            content = post.get("content", "")
            if not content:
                processed_posts.append(post)
                continue
            
            # Extract location using AI
            should_mark, loc_data = extractor.should_create_marker(content)
            
            if should_mark and loc_data:
                # Add location data to post
                post["location"] = {
                    "name": loc_data.get('name'),
                    "type": loc_data.get('type'),
                    "province": loc_data.get('province'),
                    "lat": loc_data.get('lat'),
                    "lng": loc_data.get('lng'),
                    "confidence": loc_data.get('confidence'),
                    "method": loc_data.get('source')
                }
                post["has_exact_location"] = True
                logger.info(f"[FB] Location found: {loc_data.get('name')} ({loc_data.get('confidence'):.2f})")
            else:
                # No specific location - mark accordingly
                post["location"] = None
                post["has_exact_location"] = False
                logger.debug(f"[FB] No specific location in content")
            
            processed_posts.append(post)
        
        return processed_posts


# Convenience function for simple use cases
async def fetch_facebook_posts(page_id: str, limit: int = 10, use_api: bool = False) -> List[Dict]:
    """
    Simple async function to fetch Facebook posts
    
    Usage:
        posts = await fetch_facebook_posts('thairath', limit=5)
    """
    service = FacebookService(use_web_scraper=True, use_graph_api=use_api)
    return await service.get_page_posts_async(page_id, threshold=0, limit=limit)
