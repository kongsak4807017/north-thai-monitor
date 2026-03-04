"""
Crawl Watchlist to Database
"""

import sys
import asyncio
sys.path.insert(0, 'app')

from app.database import SessionLocal, SocialMediaPost, WatchlistPage
from app.services.facebook_service import FacebookService
from datetime import datetime
from loguru import logger

logger.remove()
logger.add(sys.stderr, level="INFO")

async def crawl_watchlist():
    print("=" * 60)
    print("CRAWLING WATCHLIST TO DATABASE")
    print("=" * 60)
    
    db = SessionLocal()
    fb_service = FacebookService(use_web_scraper=True, use_graph_api=False)
    
    try:
        watchlist = db.query(WatchlistPage).filter(WatchlistPage.is_active == True).all()
        print(f"\nFound {len(watchlist)} active pages")
        
        total_posts = 0
        
        for page in watchlist:
            print(f"\nScraping: {page.page_name}")
            try:
                posts = await fb_service.get_page_posts_async(page.page_id, threshold=0, limit=5)
                print(f"   Got {len(posts)} posts")
                
                for p in posts:
                    content = p.get("content", "").strip()
                    if not content:
                        continue
                    
                    # Check if exists
                    existing = db.query(SocialMediaPost).filter(
                        SocialMediaPost.post_id == p["post_id"]
                    ).first()
                    
                    if not existing:
                        db.add(SocialMediaPost(
                            platform="facebook",
                            post_id=p["post_id"],
                            author=page.page_name,
                            content=content,
                            url=p.get("url", ""),
                            likes=p.get("likes", 0),
                            shares=p.get("shares", 0),
                            comments=p.get("comments", 0),
                            province=page.category,
                            posted_at=datetime.utcnow()
                        ))
                        total_posts += 1
                        print(f"   Saved: {content[:50]}...")
                    else:
                        print(f"   Skipped (exists): {content[:50]}...")
                        
            except Exception as e:
                print(f"   Error: {e}")
        
        db.commit()
        print(f"\n{'=' * 60}")
        print(f"TOTAL: Added {total_posts} new posts")
        print(f"{'=' * 60}")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(crawl_watchlist())
