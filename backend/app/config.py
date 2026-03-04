from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings - Production Ready"""
    
    # App
    APP_NAME: str = "Thailand Intelligence Monitor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # URLs for display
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
