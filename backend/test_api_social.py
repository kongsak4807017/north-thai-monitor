"""Test Social API"""

import sys
sys.path.insert(0, 'app')

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

response = client.get('/api/v1/social/feed?limit=10')
print(f'Status: {response.status_code}')

if response.status_code == 200:
    data = response.json()
    print(f'Posts returned: {len(data)}')
    for p in data[:5]:
        author = p.get('author', 'Unknown')
        content = p.get('content', '')[:50] if p.get('content') else ''
        likes = p.get('likes', 0)
        print(f"  - {author}: {content}... (likes: {likes})")
else:
    print(f'Error: {response.text}')
