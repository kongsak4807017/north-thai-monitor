# Update project files for production deployment
Write-Host "🔧 Updating project for production..." -ForegroundColor Cyan

$backendDir = "..\backend\app"

# 1. Update config.py for production
$configContent = @"
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings - Production Ready"""
    
    # App
    APP_NAME: str = "Thailand Intelligence Monitor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # URLs
    PUBLIC_HOST: str = "localhost"
    
    # API
    API_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"  # Accept external connections
    PORT: int = 8000
    
    # Database - Auto detect SQLite or PostgreSQL
    DATABASE_URL: str = "sqlite:///./north_thai_monitor.db"
    
    # CORS - Update with your domains
    CORS_ORIGINS: list = [
        "http://localhost:8000",
        "http://localhost",
        "https://*.onrender.com",
        "https://*.up.railway.app"
    ]
    
    # Crawler Settings
    CRAWLER_INTERVAL_MINUTES: int = 15
    MAX_NEWS_PER_SOURCE: int = 100
    NEWS_RETENTION_DAYS: int = 7
    
    # API Keys (set via environment variables)
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    TWITTER_BEARER_TOKEN: str = ""
    FACEBOOK_ACCESS_TOKEN: str = ""
    YOUTUBE_API_KEY: str = ""
    
    # File paths
    DATA_DIR: str = "./data"
    LOG_DIR: str = "./logs"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
"@

$configContent | Out-File -FilePath "$backendDir\config.py" -Encoding UTF8
Write-Host "✅ Updated config.py" -ForegroundColor Green

# 2. Update database.py for PostgreSQL support
$dbContent = @'
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from .config import get_settings

settings = get_settings()

# Database setup - Support both SQLite and PostgreSQL
database_url = settings.DATABASE_URL

if database_url.startswith("postgresql"):
    # PostgreSQL
    engine = create_engine(
        database_url,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True
    )
else:
    # SQLite
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False} if "sqlite" in database_url else {},
        pool_pre_ping=True
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class NewsItem(Base):
    """News article model"""
    __tablename__ = "news_items"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    summary = Column(Text)
    url = Column(String(1000), unique=True, index=True)
    source = Column(String(200), index=True)
    source_type = Column(String(50), default="rss")
    province = Column(String(100), index=True)
    category = Column(String(50))
    severity = Column(String(20), default="low")
    
    latitude = Column(Float)
    longitude = Column(Float)
    location_name = Column(String(200))
    
    published_at = Column(DateTime, default=datetime.utcnow)
    crawled_at = Column(DateTime, default=datetime.utcnow)
    
    engagement_score = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    
    keywords = Column(JSON)
    sentiment = Column(String(20))
    is_verified = Column(Boolean, default=False)
    
    image_url = Column(String(1000))
    video_url = Column(String(1000))


class Alert(Base):
    """Alert model for critical events"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    alert_type = Column(String(50))
    severity = Column(String(20))
    province = Column(String(100))
    
    latitude = Column(Float)
    longitude = Column(Float)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    related_news_ids = Column(JSON)


class SocialMediaPost(Base):
    """Social media post model"""
    __tablename__ = "social_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(50))
    post_id = Column(String(200), unique=True, index=True)
    author = Column(String(200))
    content = Column(Text)
    url = Column(String(1000))
    
    likes = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    views = Column(Integer, default=0)
    
    province = Column(String(100), index=True)
    category = Column(String(50))
    latitude = Column(Float)
    longitude = Column(Float)
    
    posted_at = Column(DateTime)
    crawled_at = Column(DateTime, default=datetime.utcnow)


class Source(Base):
    """News/Social Source management model"""
    __tablename__ = "sources"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    url = Column(String(500), unique=True, nullable=False)
    source_type = Column(String(50))
    zone = Column(String(50))
    is_active = Column(Boolean, default=True)
    last_crawled_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class Webcam(Base):
    """Live Webcam management model"""
    __tablename__ = "webcams"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    url = Column(String(1000), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    zone = Column(String(50))
    category = Column(String(50))
    is_active = Column(Boolean, default=True)


class WatchlistPage(Base):
    """Facebook Watchlist Registry"""
    __tablename__ = "watchlist_pages"
    
    id = Column(Integer, primary_key=True, index=True)
    page_id = Column(String(100), unique=True, index=True)
    page_name = Column(String(200))
    page_url = Column(String(500))
    category = Column(String(100))
    is_active = Column(Boolean, default=True)
    min_share_threshold = Column(Integer, default=10)
    last_sync_time = Column(DateTime)
    post_count_today = Column(Integer, default=0)
    access_token = Column(String(500))


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'@

$dbContent | Out-File -FilePath "$backendDir\database.py" -Encoding UTF8
Write-Host "✅ Updated database.py" -ForegroundColor Green

# 3. Update requirements.txt
$reqContent = @"
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy>=2.0.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-multipart>=0.0.6

# Database
psycopg2-binary>=2.9.9
aiosqlite>=0.19.0

# RSS Feed
feedparser>=6.0.11
requests>=2.31.0
beautifulsoup4>=4.12.0
lxml>=4.9.0

# Async
aiohttp>=3.9.0
apscheduler>=3.10.0

# Utilities
python-dotenv>=1.0.0
loguru>=0.7.0
httpx>=0.25.0

# Facebook Web Scraping
playwright>=1.40.0

# Thai NLP
pythainlp>=5.0.0
"@

$reqContent | Out-File -FilePath "..\backend\requirements.txt" -Encoding UTF8
Write-Host "✅ Updated requirements.txt (added psycopg2-binary)" -ForegroundColor Green

# 4. Create .env.example
$envContent = @"
# Copy this to .env and fill in your values

# Database
DATABASE_URL=sqlite:///./north_thai_monitor.db
# For PostgreSQL: DATABASE_URL=postgresql://user:pass@host:5432/dbname

# API Keys (Required for full functionality)
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_key_here

# Social Media Tokens (Optional)
FACEBOOK_ACCESS_TOKEN=your_fb_token
YOUTUBE_API_KEY=your_youtube_key
TWITTER_BEARER_TOKEN=your_twitter_token

# Settings
DEBUG=false
CRAWLER_INTERVAL_MINUTES=15
PUBLIC_HOST=localhost
"@

$envContent | Out-File -FilePath "..\backend\.env.example" -Encoding UTF8
Write-Host "✅ Created .env.example" -ForegroundColor Green

# 5. Create .gitignore for backend
$gitignore = @"
# Environment
.env
.venv
env/
venv/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so

# Database
*.db
*.sqlite3

# Logs
logs/
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
"@

$gitignore | Out-File -FilePath "..\backend\.gitignore" -Encoding UTF8
Write-Host "✅ Created .gitignore" -ForegroundColor Green

Write-Host "`n🎉 Production update complete!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Copy .env.example to .env and fill in your API keys" -ForegroundColor White
Write-Host "2. Run: .\prepare-deploy.ps1 -Platform <render|railway|docker|vps>" -ForegroundColor White
Write-Host "3. Test locally: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000" -ForegroundColor White
Write-Host "4. Deploy to your chosen platform" -ForegroundColor White