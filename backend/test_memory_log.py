"""Test Memory Log API"""

import sys
sys.path.insert(0, 'app')

from fastapi.testclient import TestClient
from app.main import app
from app.services.memory_log import get_memory_log, log_crawl

client = TestClient(app)

# Add test log
log_crawl(
    source_type='facebook',
    source_name='thairath',
    posts=[
        {'content': 'Test post 1', 'url': 'http://fb.com/1'},
        {'content': 'Test post 2', 'url': 'http://fb.com/2'}
    ],
    status='success',
    message='Crawled 2 posts from thairath',
    duration_ms=1500
)

# Test API endpoints
print("=" * 60)
print("TEST MEMORY LOG API")
print("=" * 60)

# 1. Test GET /logs/crawl
print("\n1. Testing GET /logs/crawl")
response = client.get('/api/v1/logs/crawl?limit=5')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"   Count: {data.get('count')}")
    print(f"   Response Status: {data.get('status')}")

# 2. Test GET /logs/crawl/stats
print("\n2. Testing GET /logs/crawl/stats")
response = client.get('/api/v1/logs/crawl/stats?hours=24')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    stats = data.get('stats', {})
    print(f"   Total Crawls: {stats.get('total_crawls')}")
    print(f"   Success Rate: {stats.get('success_rate')}%")
    print(f"   Total Posts: {stats.get('total_posts')}")

# 3. Test GET /logs/crawl/sources
print("\n3. Testing GET /logs/crawl/sources")
response = client.get('/api/v1/logs/crawl/sources')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"   Sources Count: {data.get('count')}")

# 4. Test GET /logs/crawl/errors
print("\n4. Testing GET /logs/crawl/errors")
response = client.get('/api/v1/logs/crawl/errors?hours=24')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"   Errors Count: {data.get('error_count')}")

# 5. Test GET /logs/social/detailed
print("\n5. Testing GET /logs/social/detailed")
response = client.get('/api/v1/logs/social/detailed?hours=24')
print(f"   Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"   Posts: {data.get('posts_count')}")
    print(f"   History: {data.get('crawl_history_count')}")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED")
print("=" * 60)
