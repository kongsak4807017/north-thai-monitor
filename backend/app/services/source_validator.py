"""
Source Validator - ระบบตรวจสอบความถูกต้องของแหล่งข่าว
"""

import asyncio
import aiohttp
import json
from datetime import datetime
from typing import Dict, List, Optional
from loguru import logger
import feedparser


class SourceValidator:
    """Validate news sources availability and health"""
    
    def __init__(self, data_dir: str = "../data"):
        self.data_dir = data_dir
        self.results = {}
        
    async def validate_all_sources(self) -> Dict:
        """Validate all configured sources"""
        try:
            with open(f"{self.data_dir}/sources_complete.json", "r", encoding="utf-8") as f:
                sources = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load sources: {e}")
            return {}
        
        logger.info("Starting source validation...")
        
        # Validate RSS feeds
        await self._validate_rss_feeds(sources.get("national_sources", {}).get("rss", []))
        
        # Validate provincial sources
        for province_code, province_data in sources.get("provinces", {}).items():
            await self._validate_province_sources(province_code, province_data)
        
        # Validate social media
        await self._validate_social_media(sources.get("national_sources", {}).get("social_media", {}))
        
        return self.results
    
    async def _validate_rss_feeds(self, feeds: List[Dict]):
        """Validate RSS feeds"""
        async with aiohttp.ClientSession() as session:
            tasks = []
            for feed in feeds:
                task = self._check_rss_feed(session, feed)
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
        self.results["rss"] = {
            "total": len(feeds),
            "working": sum(1 for r in results if isinstance(r, dict) and r.get("status") == "ok"),
            "failed": sum(1 for r in results if isinstance(r, dict) and r.get("status") == "failed"),
            "details": [r for r in results if isinstance(r, dict)]
        }
    
    async def _check_rss_feed(self, session: aiohttp.ClientSession, feed: Dict) -> Dict:
        """Check single RSS feed"""
        url = feed.get("url", "")
        name = feed.get("name", "")
        
        result = {
            "name": name,
            "url": url,
            "status": "unknown",
            "response_time": None,
            "items_count": 0,
            "last_post": None,
            "error": None
        }
        
        try:
            start = datetime.now()
            async with session.get(url, timeout=30, headers={
                "User-Agent": "Mozilla/5.0 (compatible; NorthThaiMonitor/1.0)"
            }) as response:
                elapsed = (datetime.now() - start).total_seconds()
                result["response_time"] = round(elapsed, 2)
                
                if response.status == 200:
                    content = await response.text()
                    parsed = feedparser.parse(content)
                    
                    result["status"] = "ok"
                    result["items_count"] = len(parsed.entries)
                    
                    if parsed.entries:
                        latest = parsed.entries[0]
                        result["last_post"] = latest.get("published", "unknown")
                else:
                    result["status"] = "failed"
                    result["error"] = f"HTTP {response.status}"
                    
        except asyncio.TimeoutError:
            result["status"] = "failed"
            result["error"] = "Timeout"
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result
    
    async def _validate_province_sources(self, province_code: str, province_data: Dict):
        """Validate sources for a province"""
        sources = province_data.get("sources", {})
        
        # Validate RSS
        if "rss" in sources:
            for feed in sources["rss"]:
                # Add to RSS validation
                pass
        
        # Note: Facebook, YouTube, TikTok require special handling
        # Just check if configured
        self.results[f"province_{province_code}"] = {
            "facebook_pages": len(sources.get("facebook", [])),
            "youtube_channels": len(sources.get("youtube", [])),
            "tiktok_accounts": len(sources.get("tiktok", [])),
            "websites": len(sources.get("websites", []))
        }
    
    async def _validate_social_media(self, social_media: Dict):
        """Validate social media configurations"""
        self.results["social_media"] = {
            "twitter_accounts": len(social_media.get("twitter_x", [])),
            "facebook_pages": len(social_media.get("facebook_public", [])),
            "youtube_channels": len(social_media.get("youtube_channels", [])),
            "tiktok_accounts": len(social_media.get("tiktok_accounts", [])),
            "note": "Social media validation requires API keys"
        }
    
    def generate_report(self) -> str:
        """Generate validation report"""
        lines = [
            "=" * 60,
            "Source Validation Report",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
            ""
        ]
        
        # RSS Summary
        rss = self.results.get("rss", {})
        lines.extend([
            "RSS Feeds:",
            f"  Total: {rss.get('total', 0)}",
            f"  Working: {rss.get('working', 0)}",
            f"  Failed: {rss.get('failed', 0)}",
            ""
        ])
        
        # Failed feeds
        failed = [d for d in rss.get("details", []) if d.get("status") == "failed"]
        if failed:
            lines.extend([
                "Failed RSS Feeds:",
                *[f"  - {f['name']}: {f['error']}" for f in failed],
                ""
            ])
        
        # Social Media
        social = self.results.get("social_media", {})
        lines.extend([
            "Social Media Sources:",
            f"  Twitter/X: {social.get('twitter_accounts', 0)}",
            f"  Facebook: {social.get('facebook_pages', 0)}",
            f"  YouTube: {social.get('youtube_channels', 0)}",
            f"  TikTok: {social.get('tiktok_accounts', 0)}",
            ""
        ])
        
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    async def test_specific_source(self, url: str, source_type: str = "rss") -> Dict:
        """Test a specific source"""
        if source_type == "rss":
            async with aiohttp.ClientSession() as session:
                return await self._check_rss_feed(session, {"url": url, "name": "Test"})
        return {"status": "unknown", "error": "Unsupported source type"}


async def main():
    """CLI for source validation"""
    validator = SourceValidator()
    results = await validator.validate_all_sources()
    
    print(validator.generate_report())
    
    # Save results
    with open("source_validation_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("\nDetailed report saved to: source_validation_report.json")


if __name__ == "__main__":
    asyncio.run(main())
