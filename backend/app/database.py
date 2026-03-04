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
    source_type = Column(String(50), default="rss")  # rss, facebook, twitter, youtube, tiktok
    province = Column(String(100), index=True)
    category = Column(String(50), index=True)  # disaster, health, security, economy, social, general
    severity = Column(String(20), default="low")  # critical, high, medium, low
    
    # Location
    latitude = Column(Float)
    longitude = Column(Float)
    location_name = Column(String(200))
    
    # Metadata
    published_at = Column(DateTime, default=datetime.utcnow)
    crawled_at = Column(DateTime, default=datetime.utcnow)
    
    # Social metrics
    engagement_score = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    
    # AI Analysis
    keywords = Column(JSON)
    sentiment = Column(String(20))  # positive, negative, neutral
    is_verified = Column(Boolean, default=False)
    
    # Media
    image_url = Column(String(1000))
    video_url = Column(String(1000))


class Alert(Base):
    """Alert model for critical events"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    alert_type = Column(String(50))  # disaster, health, security
    severity = Column(String(20))  # critical, high, medium, low
    province = Column(String(100))
    
    latitude = Column(Float)
    longitude = Column(Float)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    # Related news
    related_news_ids = Column(JSON)


class SocialMediaPost(Base):
    """Social media post model"""
    __tablename__ = "social_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(50))  # facebook, twitter, youtube, tiktok
    post_id = Column(String(200), unique=True, index=True)
    author = Column(String(200))
    content = Column(Text)
    url = Column(String(1000))
    
    # Engagement
    likes = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    views = Column(Integer, default=0)
    
    # Location & Category (AI-extracted)
    province = Column(String(100), index=True)
    category = Column(String(50))
    latitude = Column(Float)  # Added for map marker
    longitude = Column(Float)  # Added for map marker
    
    posted_at = Column(DateTime)
    crawled_at = Column(DateTime, default=datetime.utcnow)


class Source(Base):
    """News/Social Source management model"""
    __tablename__ = "sources"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    url = Column(String(500), unique=True, nullable=False)
    source_type = Column(String(50))  # rss, facebook, youtube
    zone = Column(String(50)) # national, north, etc.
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
    category = Column(String(50)) # traffic, tourism, water
    is_active = Column(Boolean, default=True)



class WatchlistPage(Base):
    """Facebook Watchlist Registry"""
    __tablename__ = "watchlist_pages"
    
    id = Column(Integer, primary_key=True, index=True)
    page_id = Column(String(100), unique=True, index=True)
    page_name = Column(String(200))
    page_url = Column(String(500))
    category = Column(String(100)) # e.g., Local News, Emergency
    is_active = Column(Boolean, default=True)
    min_share_threshold = Column(Integer, default=10)
    last_sync_time = Column(DateTime)
    post_count_today = Column(Integer, default=0)
    access_token = Column(String(500)) # Page-specific token if needed





# Create tables
def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
