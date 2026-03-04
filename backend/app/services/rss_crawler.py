import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger
import json
import re
from urllib.parse import urljoin, urlparse
import asyncio
import aiohttp

# Import AI Location Extractor
try:
    from .ai_location_extractor import EnhancedLocationExtractor
    AI_LOCATION_AVAILABLE = True
except ImportError:
    AI_LOCATION_AVAILABLE = False
    logger.warning("AI Location Extractor not available")


class RSSCrawler:
    """RSS Feed Crawler for Thai news sources"""
    
    def __init__(self, data_dir: str = "../data"):
        self.data_dir = data_dir
        self.sources = self._load_sources()
        self.keywords = self.sources.get("keywords", {})
        
    def _load_sources(self) -> dict:
        """Load news sources configuration"""
        try:
            with open(f"{self.data_dir}/sources.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load sources: {e}")
            return {"provinces": {}, "national_sources": {"rss": []}}
    
    def _extract_provinces(self, text: str) -> List[str]:
        """Extract mentioned zones/regions from text. Kept method name for backward compatibility."""
        provinces = []
        text_lower = text.lower()
        
        zones = self.sources.get("zones", {})
        for zone_code, zone_data in zones.items():
            zone_keywords = zone_data.get("keywords", [])
            for keyword in zone_keywords:
                if keyword.lower() in text_lower:
                    if zone_code not in provinces:
                        provinces.append(zone_code)
                    break # Move to next zone once matched
                    
        return provinces
    
    def _categorize_news(self, title: str, content: str = "") -> tuple:
        """Categorize news and determine severity"""
        text = f"{title} {content}".lower()
        
        # Check categories
        categories = {
            "disaster": ["น้ำท่วม", "ดินถล่ม", "ไฟป่า", "แผ่นดินไหว", "ภัยแล้ง", "flood", "landslide", "wildfire"],
            "health": ["ไข้เลือดออก", "โรคระบาด", "PM2.5", "หมอกควัน", "โควิด", "dengue", "epidemic"],
            "security": ["อุบัติเหตุ", "ยาเสพติด", "accident", "drug"],
            "economy": ["ราคา", "การเกษตร", "ท่องเที่ยว", "price", "agriculture", "tourism"],
            "social": ["การศึกษา", "คุณภาพชีวิต", "education", "poverty"]
        }
        
        for category, keywords in categories.items():
            if any(kw.lower() in text for kw in keywords):
                # Determine severity
                if category == "disaster":
                    critical_keywords = ["ดับ", "ตาย", "บาดเจ็บสาหัส", "evacuate", "เสียชีวิต"]
                    if any(kw in text for kw in critical_keywords):
                        return category, "critical"
                    return category, "high"
                elif category == "health":
                    if "ระบาด" in text or "epidemic" in text:
                        return category, "high"
                    return category, "medium"
                return category, "medium"
        
        return "general", "low"
    
    def _extract_location(self, title: str, content: str) -> Optional[Dict]:
        """Extract location information from text"""
        # Try to find district/amphoe patterns
        patterns = [
            r'อ\.(\S+)',  # อ.xxx
            r'อำเภอ(\S+)',  # อำเภอxxx
            r'ต\.(\S+)',  # ต.xxx
            r'ตำบล(\S+)',  # ตำบลxxx
        ]
        
        text = f"{title} {content}"
        location_name = None
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                location_name = match.group(1)
                break
        
        return {"name": location_name} if location_name else None

    def _extract_keywords(self, title: str, content: str) -> List[str]:
        """Extract relevant keywords from text"""
        text = f"{title} {content}".lower()
        keywords = []
        for cat, kws in self.keywords.items():
            for kw in kws:
                if kw.lower() in text and kw not in keywords:
                    keywords.append(kw)
        return keywords[:10]

    async def _fetch_feed(self, session: aiohttp.ClientSession, source: Dict) -> List[Dict]:
        """Fetch and parse RSS feed with zone coordinate mapping"""
        news_items = []
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            async with session.get(source["url"], headers=headers, timeout=30) as response:
                if response.status != 200:
                    return []
                
                # Read as bytes to let feedparser handle encoding detection
                content_bytes = await response.read()
                feed = feedparser.parse(content_bytes)
                
                # If feed is empty, it might be a regular HTML website
                if not feed.entries:
                    from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
                    import warnings
                    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
                    
                    soup = BeautifulSoup(content_bytes, 'lxml') # Changed from html.parser to lxml
                    
                    # Smart Scrape: Look for <a> tags with h1, h2, h3 inside or class names containing 'title' or 'head'
                    links = soup.find_all('a', href=True)
                    seen_urls = set()
                    
                    for a in links:
                        if len(feed.entries) >= 20: break
                        
                        text = a.get_text(strip=True)
                        if len(text) < 20: continue # Skip short links like "Read more" or "Home"
                        
                        # Check if it's a news-like link (often has dates, IDs, or is deep nested)
                        href = a['href']
                        if href.startswith('/'):
                            from urllib.parse import urljoin
                            href = urljoin(source["url"], href)
                            
                        if href in seen_urls: continue
                        seen_urls.add(href)
                        
                        # Create mock feed entry
                        feed.entries.append({
                            "title": text,
                            "link": href,
                            "summary": "Scraped directly from web page.",
                            "published": datetime.now().isoformat()
                        })
                        
                for entry in feed.entries[:20]:
                    title = entry.get("title", "")
                    link = entry.get("link", "")
                    published = entry.get("published", "")
                    summary = entry.get("summary", "")
                    
                    zones = self._extract_provinces(f"{title} {summary}")
                    category, severity = self._categorize_news(title, summary)
                    
                    # Use AI Location Extractor to determine exact location
                    location = None
                    if AI_LOCATION_AVAILABLE:
                        extractor = EnhancedLocationExtractor()
                        should_mark, loc_data = extractor.should_create_marker(title + " " + summary, precision='precise')
                        if should_mark and loc_data:
                            location = {
                                "name": loc_data.get('name'),
                                "province": loc_data.get('province'),
                                "lat": loc_data.get('lat'),
                                "lng": loc_data.get('lng'),
                                "confidence": loc_data.get('confidence'),
                                "method": loc_data.get('source'),
                                "type": loc_data.get('type')
                            }
                            logger.info(f"[RSS] AI Location found: {location['province']} ({location['confidence']:.2f})")
                        else:
                            # No specific location found - don't create marker
                            logger.debug(f"[RSS] No specific location for: {title[:50]}...")
                    
                    try:
                        pub_date = datetime.now()
                        if published:
                            pub_date = datetime(*entry.published_parsed[:6])
                    except:
                        pub_date = datetime.now()
                    
                    news_item = {
                        "title": title,
                        "url": link,
                        "content": summary,
                        "source": source["name"],
                        "source_type": "rss",
                        "category": category,
                        "severity": severity,
                        "published_at": pub_date,
                        "provinces": zones,
                        "location": location,  # None if no specific location
                        "keywords": self._extract_keywords(title, summary)
                    }
                    news_items.append(news_item)
        except Exception as e:
            logger.error(f"Error fetching {source['name']}: {e}")
        return news_items

    async def crawl_all(self) -> List[Dict]:
        """Crawl all active sources from Database"""
        all_news = []
        
        # Open DB session
        from ..database import SessionLocal, Source
        db = SessionLocal()
        
        try:
            # Get only active RSS sources
            sources = db.query(Source).filter(Source.is_active == True, Source.source_type == "rss").all()
            
            logger.info(f"Starting crawl of {len(sources)} active sources from DB...")
            
            async with aiohttp.ClientSession() as session:
                tasks = []
                for s in sources:
                    # Convert DB model to dict for _fetch_feed compatibility
                    source_dict = {"name": s.name, "url": s.url, "zone": s.zone}
                    tasks.append(self._fetch_feed(session, source_dict))
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                for r in results:
                    if isinstance(r, list): all_news.extend(r)
        finally:
            db.close()
            
        return all_news
    
    def crawl_sync(self) -> List[Dict]:
        """Synchronous wrapper for crawl_all"""
        return asyncio.run(self.crawl_all())
