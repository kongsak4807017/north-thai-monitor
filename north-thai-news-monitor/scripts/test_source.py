import feedparser
import requests
import json
import sys
from datetime import datetime
from loguru import logger

def test_rss_source(url: str):
    """Test a single RSS feed source"""
    logger.info(f"Testing RSS feed: {url}")
    
    try:
        response = requests.get(url, timeout=15, headers={
            "User-Agent": "Mozilla/5.0 (compatible; NorthThaiMonitor/1.0)"
        })
        
        if response.status_code != 200:
            logger.error(f"Failed to fetch: HTTP {response.status_code}")
            return
            
        parsed = feedparser.parse(response.text)
        
        if not parsed.entries:
            logger.warning("Feed is valid but contains no entries")
        else:
            logger.success(f"Successfully fetched {len(parsed.entries)} entries")
            
            # Show first entry
            first = parsed.entries[0]
            print("
Latest News Item:")
            print("-" * 30)
            print(f"Title: {first.get('title', 'No Title')}")
            print(f"Date: {first.get('published', 'No Date')}")
            print(f"Link: {first.get('link', 'No Link')}")
            print("-" * 30)
            
            # Categorization test
            title = first.get('title', '').lower()
            summary = first.get('summary', '').lower()
            text = f"{title} {summary}"
            
            # Sample keywords
            disaster_kw = ["น้ำท่วม", "ดินถล่ม", "ไฟป่า", "แผ่นดินไหว", "flood", "landslide", "wildfire"]
            health_kw = ["ไข้เลือดออก", "โรคระบาด", "pm2.5", "หมอกควัน", "dengue", "epidemic"]
            
            category = "general"
            if any(kw in text for kw in disaster_kw):
                category = "disaster"
            elif any(kw in text for kw in health_kw):
                category = "health"
                
            print(f"Detected Category (Sample Test): {category.upper()}")
            
    except Exception as e:
        logger.error(f"Error testing source: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_source.py <RSS_URL>")
        sys.exit(1)
        
    url = sys.argv[1]
    test_rss_source(url)
