#!/usr/bin/env python3
"""
Run script for North Thailand News Monitor Backend
"""

import uvicorn
import sys
from pathlib import Path

# Fix encoding for Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import get_settings
from app.database import init_db

if __name__ == "__main__":
    settings = get_settings()
    
    public_url = f"http://{settings.PUBLIC_HOST}:{settings.PORT}"
    
    print("=" * 50)
    print(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    print("=" * 50)
    print()
    print(f"  Server is running at: {public_url}")
    print()
    print(f"  Dashboard:  {public_url}/static/index.html")
    print(f"  API Docs:   {public_url}/docs")
    print(f"  API:        {public_url}/api/v1")
    print()
    print("  Press Ctrl+C to stop")
    print("=" * 50)
    print()
    
    # Initialize database
    print("[*] Initializing database...")
    init_db()
    print("[OK] Database ready")
    print()
    
    # Run server
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
