"""Debug Watchlist Issue"""

import sys
import asyncio
sys.path.insert(0, 'app')

from app.services.facebook_service import FacebookService
from app.services.ai_location_extractor import EnhancedLocationExtractor
from app.database import SessionLocal, SocialMediaPost, WatchlistPage
from datetime import datetime

async def test():
    print("="*60)
    print("TESTING WATCHLIST CRAWL")
    print("="*60)
    
    db = SessionLocal()
    fb = FacebookService(use_web_scraper=True, use_graph_api=False)
    extractor = EnhancedLocationExtractor()
    
    watchlist = db.query(WatchlistPage).filter(WatchlistPage.is_active == True).all()
    print(f"\nActive Watchlist: {len(watchlist)} pages")
    
    total_posts = 0
    total_with_location = 0
    
    for page in watchlist:
        print(f"\nProcessing: {page.page_name}")
        try:
            posts = await fb.get_page_posts_async(page.page_id, limit=5)
            print(f"  Got {len(posts)} posts")
            
            for p in posts:
                content = p.get("content", "")
                summary = f"[WATCHLIST] {page.page_name}: {content[:180]}..."
                
                # Check location
                should_mark, loc_data = extractor.should_create_marker(content)
                
                if should_mark and loc_data:
                    print(f"  [OK] Location: {loc_data['name']}")
                    total_with_location += 1
                else:
                    print(f"  [SKIP] No location")
                
                # Save to DB
                db.add(SocialMediaPost(
                    platform="facebook",
                    post_id=p["post_id"],
                    author=page.page_name,
                    content=summary,
                    url=p.get("url", ""),
                    likes=p.get("interactions", 0),
                    province=loc_data.get("province") if loc_data else page.category,
                    latitude=loc_data.get("lat") if loc_data else None,
                    longitude=loc_data.get("lng") if loc_data else None,
                    posted_at=datetime.utcnow()
                ))
                total_posts += 1
                
        except Exception as e:
            print(f"  ERROR: {e}")
    
    db.commit()
    print(f"\n{'='*60}")
    print(f"SUMMARY: Added {total_posts} posts ({total_with_location} with location)")
    print(f"{'='*60}")
    
    db.close()

if __name__ == "__main__":
    asyncio.run(test())
