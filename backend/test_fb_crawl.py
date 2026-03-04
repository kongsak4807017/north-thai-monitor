"""Test Facebook Crawl"""
import sys
import asyncio
sys.path.insert(0, 'app')

from app.services.facebook_service import FacebookService

async def test():
    fb = FacebookService(use_web_scraper=True, use_graph_api=False)
    
    print("Testing thairath...")
    posts = await fb.get_page_posts_async('thairath', threshold=0, limit=3)
    print(f"Got {len(posts)} posts")
    
    for i, p in enumerate(posts):
        print(f"\nPost {i+1}:")
        print(f"  ID: {p.get('post_id')}")
        print(f"  Content: {p.get('content', 'NO CONTENT')[:100]}")
        print(f"  URL: {p.get('url', 'NO URL')[:60]}")
        print(f"  Likes: {p.get('likes')}, Shares: {p.get('shares')}")
        print(f"  Interactions: {p.get('interactions')}")

if __name__ == "__main__":
    asyncio.run(test())
