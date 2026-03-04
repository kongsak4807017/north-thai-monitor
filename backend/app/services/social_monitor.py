import asyncio
import aiohttp
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger
import re

from .youtube_service import YouTubeService
from .facebook_service import FacebookService

class SocialMediaMonitor:
    """
    Social Media Monitor - REAL DATA ONLY
    Disabled all sample/mock fallbacks to ensure DB integrity.
    """
    
    def __init__(self, data_dir: str = "../data"):
        self.youtube_service = YouTubeService()
        self.facebook_service = FacebookService()
        
    async def crawl_all(self) -> Dict[str, List[Dict]]:
        """Crawl actual data. Returns empty lists if APIs fail."""
        logger.info("Starting real social media crawl...")
        
        # We only want real results now
        all_posts = {
            "youtube": [],
            "twitter": [],
            "facebook": [],
            "tiktok": []
        }
        
        # Note: Actual crawling is now handled by main.py loop 
        # using FacebookService and YouTubeService directly for better control.
        return all_posts
