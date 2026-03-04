"""
Test script สำหรับ Facebook Web Scraper
ใช้ทดสอบการทำงานของ scraper โดยไม่ต้องรัน server ทั้งหมด
"""

import asyncio
import sys
import os

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from services.facebook_web_scraper import FacebookWebScraper, FacebookScraperManager, test_scraper
from services.facebook_service import FacebookService
from loguru import logger

# Configure logging
logger.remove()
logger.add(sys.stderr, level="INFO")


async def test_basic_scraper():
    """ทดสอบ scraping จาก public page"""
    print("\n" + "="*60)
    print("TEST 1: Basic Facebook Web Scraper")
    print("="*60)
    
    # Test pages (public pages ที่ไม่ต้อง login)
    test_pages = [
        "bbcnews",
        "facebook",
        "google"
    ]
    
    async with FacebookWebScraper(headless=False) as scraper:  # headless=False เพื่อดูการทำงาน
        for page in test_pages:
            print(f"\n📱 Testing page: {page}")
            print("-" * 40)
            
            try:
                posts = await scraper.get_page_posts(page, limit=3)
                
                if posts:
                    print(f"✅ Found {len(posts)} posts")
                    for i, post in enumerate(posts[:2], 1):
                        print(f"\n  Post {i}:")
                        print(f"    Author: {post.author}")
                        print(f"    Content: {post.content[:100]}...")
                        print(f"    Interactions: {post.likes} likes, {post.shares} shares")
                else:
                    print("⚠️ No posts found (page might require login)")
                    
            except Exception as e:
                print(f"❌ Error: {e}")


async def test_facebook_service():
    """ทดสอบ Facebook Service ที่รวม API และ Scraper"""
    print("\n" + "="*60)
    print("TEST 2: Facebook Service (Hybrid Mode)")
    print("="*60)
    
    # ใช้เฉพาะ Web Scraper (ไม่ต้องใช้ Token)
    fb = FacebookService(
        use_web_scraper=True,
        use_graph_api=False
    )
    
    test_pages = ["bbcnews"]
    
    for page in test_pages:
        print(f"\n📱 Testing page: {page}")
        print("-" * 40)
        
        try:
            posts = fb.get_page_posts(page, threshold=0, limit=3)
            
            if posts:
                print(f"✅ Found {len(posts)} posts via FacebookService")
                for i, post in enumerate(posts[:2], 1):
                    print(f"\n  Post {i}:")
                    print(f"    ID: {post.get('post_id', 'N/A')}")
                    print(f"    Content: {post.get('content', '')[:80]}...")
            else:
                print("⚠️ No posts found")
                
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_scraper_manager():
    """ทดสอบ Scraper Manager"""
    print("\n" + "="*60)
    print("TEST 3: Facebook Scraper Manager")
    print("="*60)
    
    async with FacebookScraperManager(use_scraper=True, use_api=False) as manager:
        posts = await manager.get_page_posts("bbcnews", limit=3)
        
        print(f"\n📊 Results:")
        print(f"   Total posts: {len(posts)}")
        
        for post in posts[:2]:
            print(f"\n   - {post.get('author', 'Unknown')}: {post.get('content', '')[:60]}...")


def print_usage_guide():
    """แสดงคู่มือการใช้งาน"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║           Facebook Web Scraper - Usage Guide                     ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  1. ใช้งานผ่าน FacebookService (แนะนำ):                         ║
║                                                                  ║
║     from services.facebook_service import FacebookService        ║
║                                                                  ║
║     # ใช้ Web Scraper เท่านั้น (ไม่ต้องใช้ Token)                ║
║     fb = FacebookService(use_web_scraper=True,                   ║
║                          use_graph_api=False)                    ║
║     posts = fb.get_page_posts("page_name", limit=10)             ║
║                                                                  ║
║     # ใช้ทั้ง API และ Scraper (Hybrid mode)                      ║
║     fb = FacebookService(use_web_scraper=True,                   ║
║                          use_graph_api=True)                     ║
║     posts = fb.get_page_posts("page_name", limit=10)             ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  2. ใช้งานผ่าน FacebookWebScraper โดยตรง:                       ║
║                                                                  ║
║     from services.facebook_web_scraper import FacebookWebScraper ║
║                                                                  ║
║     async with FacebookWebScraper(headless=True) as scraper:     ║
║         posts = await scraper.get_page_posts("page_name", 5)     ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  3. ใช้งานแบบ Synchronous:                                       ║
║                                                                  ║
║     from services.facebook_web_scraper import scrape_facebook_page
║                                                                  ║
║     posts = scrape_facebook_page("page_name", limit=5)           ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  ⚠️  ข้อจำกัด:                                                   ║
║     - รองรับเฉพาะ Public Pages เท่านั้น                         ║
║     - Facebook อาจ block IP ถ้า request ถี่เกินไป               ║
║     - โครงสร้าง HTML อาจเปลี่ยนแปลงได้                           ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
""")


if __name__ == "__main__":
    print_usage_guide()
    
    # Run tests
    print("\n🚀 Starting tests...\n")
    
    try:
        # Test 1: Basic scraper
        asyncio.run(test_basic_scraper())
    except Exception as e:
        print(f"\n❌ Test 1 failed: {e}")
    
    try:
        # Test 2: Facebook Service
        asyncio.run(test_facebook_service())
    except Exception as e:
        print(f"\n❌ Test 2 failed: {e}")
    
    try:
        # Test 3: Scraper Manager
        asyncio.run(test_scraper_manager())
    except Exception as e:
        print(f"\n❌ Test 3 failed: {e}")
    
    print("\n" + "="*60)
    print("Tests completed!")
    print("="*60)
