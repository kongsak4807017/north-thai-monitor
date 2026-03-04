"""Test engagement extraction"""

import sys
sys.path.insert(0, 'app')

from app.services.facebook_web_scraper import FacebookWebScraper

def test_engagement():
    print("Testing Facebook Engagement Extraction")
    print("=" * 60)
    
    scraper = FacebookWebScraper(headless=True)
    posts = scraper.get_page_posts('thairath', limit=3)
    
    print(f"\nFound {len(posts)} posts:\n")
    
    for i, post in enumerate(posts, 1):
        print(f"Post {i}:")
        print(f"  Content: {post.get('content', '')[:80]}...")
        print(f"  Likes: {post.get('likes', 0)}")
        print(f"  Shares: {post.get('shares', 0)}")
        print(f"  Comments: {post.get('comments', 0)}")
        print()

if __name__ == "__main__":
    test_engagement()
