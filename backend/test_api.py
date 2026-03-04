"""
Test API endpoints
"""

import sys
sys.path.insert(0, 'app')

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_social_feed():
    """Test social feed API"""
    print("Testing /api/v1/social/feed")
    print("=" * 60)
    
    response = client.get("/api/v1/social/feed")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Posts count: {len(data)}")
        
        for i, post in enumerate(data[:3], 1):
            print(f"\nPost {i}:")
            print(f"  Platform: {post.get('platform')}")
            print(f"  Author: {post.get('author')}")
            print(f"  Content preview: {post.get('content', '')[:80]}...")
            print(f"  Likes: {post.get('likes')}")
    else:
        print(f"Error: {response.text}")

def test_scrape_status():
    """Test scraper status API"""
    print("\n\nTesting /api/v1/social/scrape/status")
    print("=" * 60)
    
    response = client.get("/api/v1/social/scrape/status")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Status: {data.get('status')}")
        print(f"Default mode: {data.get('default_mode')}")
        
        scrapers = data.get('scrapers', {})
        for name, info in scrapers.items():
            print(f"\n  {name}:")
            print(f"    Available: {info.get('available')}")
            print(f"    Type: {info.get('type')}")

if __name__ == "__main__":
    test_social_feed()
    test_scrape_status()
