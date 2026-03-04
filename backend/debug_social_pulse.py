"""
Debug script สำหรับตรวจสอบ Social Pulse
"""

import sys
import asyncio
sys.path.insert(0, 'app')

from app.database import SessionLocal, WatchlistPage, SocialMediaPost
from app.services.facebook_web_scraper import FacebookWebScraper
from app.services.facebook_service import FacebookService
from sqlalchemy import desc
from loguru import logger
from datetime import datetime

logger.remove()
logger.add(sys.stderr, level="INFO")


def check_database():
    """ตรวจสอบข้อมูลในฐานข้อมูล"""
    print("=" * 60)
    print("1. CHECKING DATABASE")
    print("=" * 60)
    
    db = SessionLocal()
    
    # Check Watchlist
    watchlist = db.query(WatchlistPage).filter(WatchlistPage.is_active == True).all()
    print(f"\nActive Watchlist Pages: {len(watchlist)}")
    for w in watchlist:
        print(f"  - {w.page_name} (ID: {w.page_id})")
    
    # Check Social Posts
    posts = db.query(SocialMediaPost).all()
    print(f"\nSocial Media Posts: {len(posts)}")
    
    db.close()
    return watchlist


async def test_web_scraper():
    """ทดสอบ Web Scraper โดยตรง"""
    print("\n" + "=" * 60)
    print("2. TESTING FACEBOOK WEB SCRAPER")
    print("=" * 60)
    
    test_pages = ['thairath', 'khaosod']
    
    async with FacebookWebScraper(headless=True) as scraper:
        for page_name in test_pages:
            print(f"\nTesting: {page_name}")
            print("-" * 40)
            try:
                posts = await scraper.get_page_posts(page_name, limit=3)
                print(f"  Result: {len(posts)} posts found")
                
                for i, post in enumerate(posts[:2], 1):
                    content = post.get('content', '')[:80]
                    print(f"  Post {i}: {content}...")
                    
            except Exception as e:
                print(f"  ERROR: {e}")


async def test_facebook_service_async():
    """ทดสอบ Facebook Service (Async version)"""
    print("\n" + "=" * 60)
    print("3. TESTING FACEBOOK SERVICE (ASYNC)")
    print("=" * 60)
    
    fb = FacebookService(use_web_scraper=True, use_graph_api=False)
    
    test_pages = ['thairath', 'khaosod']
    
    for page_name in test_pages:
        print(f"\nTesting: {page_name}")
        print("-" * 40)
        try:
            posts = await fb.get_page_posts_async(page_name, threshold=0, limit=3)
            print(f"  Result: {len(posts)} posts found")
            
            for i, post in enumerate(posts[:2], 1):
                content = post.get('content', '')[:80]
                print(f"  Post {i}: {content}...")
                
        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback
            traceback.print_exc()


async def manual_crawl():
    """ทดสอบการ crawl และบันทึกลง database"""
    print("\n" + "=" * 60)
    print("4. MANUAL CRAWL TEST")
    print("=" * 60)
    
    db = SessionLocal()
    
    try:
        fb_service = FacebookService(use_web_scraper=True, use_graph_api=False)
        watchlist = db.query(WatchlistPage).filter(WatchlistPage.is_active == True).all()
        
        print(f"Found {len(watchlist)} active pages")
        
        social_count = 0
        for page in watchlist:
            print(f"\nProcessing: {page.page_name}")
            try:
                # ใช้ async method
                posts = await fb_service.get_page_posts_async(page.page_id, limit=5)
                print(f"  Got {len(posts)} posts")
                
                for p in posts:
                    content = p.get("content", "")
                    summary = f"[WATCHLIST] {page.page_name}: {content[:180]}..."
                    
                    # Check if post already exists
                    existing = db.query(SocialMediaPost).filter(
                        SocialMediaPost.post_id == p["post_id"]
                    ).first()
                    
                    if not existing:
                        db.add(SocialMediaPost(
                            platform="facebook",
                            post_id=p["post_id"],
                            author=page.page_name,
                            content=summary,
                            url=p.get("url", ""),
                            likes=p.get("interactions", 0),
                            province=page.category,
                            posted_at=datetime.utcnow()
                        ))
                        social_count += 1
                        print(f"  Added: {p['post_id'][:30]}...")
                    else:
                        print(f"  Skipped (exists): {p['post_id'][:30]}...")
                        
            except Exception as e:
                print(f"  ERROR: {e}")
                import traceback
                traceback.print_exc()
        
        db.commit()
        print(f"\nTotal posts added: {social_count}")
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    # 1. Check database
    watchlist = check_database()
    
    if not watchlist:
        print("\n[!] No active watchlist pages found!")
        print("Please add pages via the settings or database.")
        sys.exit(1)
    
    # Run async tests
    async def run_all_tests():
        # 2. Test web scraper directly
        await test_web_scraper()
        
        # 3. Test Facebook Service (async)
        await test_facebook_service_async()
        
        # 4. Manual crawl and save
        await manual_crawl()
    
    asyncio.run(run_all_tests())
    
    # 5. Check database again
    print("\n" + "=" * 60)
    print("5. FINAL DATABASE CHECK")
    print("=" * 60)
    db = SessionLocal()
    posts = db.query(SocialMediaPost).all()
    print(f"Total Social Media Posts: {len(posts)}")
    for p in posts:
        print(f"  - {p.platform}: {p.author} - {p.content[:50]}...")
    db.close()
