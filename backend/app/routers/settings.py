from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import os
from ..database import get_db, Source, Webcam, WatchlistPage, init_db
from ..services.facebook_service import FacebookService

router = APIRouter(prefix="/settings", tags=["Settings"])

class SourceSchema(BaseModel):
    name: str
    url: str
    zone: str
    source_type: Optional[str] = "rss"
    is_active: Optional[bool] = True

class WatchlistSchema(BaseModel):
    page_id: str
    category: Optional[str] = "General"
    threshold: Optional[int] = 10

class WebcamSchema(BaseModel):
    name: str
    url: str
    lat: float
    lng: float
    zone: Optional[str] = "north"
    category: Optional[str] = "traffic"
    is_active: Optional[bool] = True

@router.get("/sources")
async def get_all_sources(db: Session = Depends(get_db)):
    sources = db.query(Source).all()
    if not sources:
        news_seeds = [
            {"name": "Thairath Latest", "url": "https://www.thairath.co.th/rss/news", "zone": "national"},
            {"name": "Matichon News", "url": "https://www.matichon.co.th/feed", "zone": "national"},
            {"name": "Khaosod Latest", "url": "https://www.khaosod.co.th/feed", "zone": "national"},
            {"name": "Thai PBS", "url": "https://www.thaipbs.or.th/rss/news", "zone": "national"}
        ]
        for s in news_seeds:
            db.add(Source(name=s["name"], url=s["url"], zone=s["zone"], source_type="rss"))
        db.commit()
        sources = db.query(Source).all()
    return sources

@router.post("/sources/{source_id}/toggle")
async def toggle_source(source_id: int, db: Session = Depends(get_db)):
    s = db.query(Source).filter(Source.id == source_id).first()
    if s: 
        s.is_active = not s.is_active
        db.commit()
        return {"is_active": s.is_active}
    raise HTTPException(status_code=404)

@router.delete("/sources/{source_id}")
async def delete_source(source_id: int, db: Session = Depends(get_db)):
    """ลบแหล่งข่าว RSS ออกจากระบบ"""
    s = db.query(Source).filter(Source.id == source_id).first()
    if s:
        db.delete(s)
        db.commit()
        return {"status": "deleted", "name": s.name}
    raise HTTPException(status_code=404, detail="Source not found")

@router.post("/sources/add")
async def add_source(entry: SourceSchema, db: Session = Depends(get_db)):
    """เพิ่มแหล่งข่าว RSS ใหม่เข้าระบบ"""
    # Check if URL already exists
    existing = db.query(Source).filter(Source.url == entry.url).first()
    if existing:
        raise HTTPException(status_code=400, detail="URL already exists")
    
    new_source = Source(
        name=entry.name,
        url=entry.url,
        zone=entry.zone,
        source_type=entry.source_type or "rss",
        is_active=entry.is_active if entry.is_active is not None else True
    )
    try:
        db.add(new_source)
        db.commit()
        db.refresh(new_source)
        return {"status": "success", "id": new_source.id, "name": new_source.name}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@router.get("/watchlist")
async def get_watchlist(db: Session = Depends(get_db)):
    return db.query(WatchlistPage).all()

@router.post("/watchlist/add")
async def add_to_watchlist(entry: WatchlistSchema, db: Session = Depends(get_db)):
    """Add FB Page directly to Registry without strict Graph API pre-check to ensure usability."""
    # Logic: Extract clean slug from potential URL or ID
    page_id = extract_facebook_page_id(entry.page_id)
    
    if not page_id:
        raise HTTPException(status_code=400, detail="Invalid Facebook URL or page ID")
    
    # Check if exists
    existing = db.query(WatchlistPage).filter(WatchlistPage.page_id == page_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Page already exists in registry")

    new_page = WatchlistPage(
        page_id=page_id,
        page_name=page_id.upper(), # Initial display name
        page_url=f"https://www.facebook.com/{page_id}",
        category=entry.category,
        min_share_threshold=entry.threshold,
        is_active=True
    )
    try:
        db.add(new_page)
        db.commit()
        return {"status": "success", "page": page_id}
    except:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database Error")


def extract_facebook_page_id(input_str: str) -> str:
    """
    Extract Facebook page ID/slug from various URL formats or direct input.
    
    Supported formats:
    - Direct page ID: "thairath", "BBCThai"
    - Full URL: "https://www.facebook.com/thairath"
    - URL with trailing slash: "https://www.facebook.com/thairath/"
    - Post URL: "https://www.facebook.com/thairath/posts/123456"
    - Profile URL: "https://www.facebook.com/profile.php?id=12345"
    - Mobile URL: "https://m.facebook.com/thairath"
    - Short URL: "fb.com/thairath"
    """
    if not input_str or not input_str.strip():
        return ""
    
    # Trim whitespace
    page_id = input_str.strip()
    
    # If no facebook.com in string, assume it's a direct page ID
    if "facebook.com" not in page_id and "fb.com" not in page_id:
        # Clean up any @ symbol at start
        return page_id.lstrip('@')
    
    # Parse URL
    from urllib.parse import urlparse, parse_qs
    
    # Normalize URL
    if page_id.startswith("fb.com"):
        page_id = "https://www.facebook.com" + page_id[6:]
    elif not page_id.startswith("http"):
        page_id = "https://" + page_id
    
    try:
        parsed = urlparse(page_id)
        path_parts = [p for p in parsed.path.split('/') if p]
        
        if not path_parts:
            return ""
        
        # Handle profile.php?id=xxx format
        if path_parts[0] == "profile.php":
            query_params = parse_qs(parsed.query)
            if 'id' in query_params:
                return query_params['id'][0]
            return ""
        
        # Handle /groups/xxx format - skip "groups"
        if path_parts[0] == "groups" and len(path_parts) > 1:
            return path_parts[1]
        
        # Handle /pages/xxx/yyy format
        if path_parts[0] == "pages" and len(path_parts) > 1:
            return path_parts[1]
        
        # Handle regular page URL: /pagename or /pagename/posts/xxx
        # Return the first path component (the page slug)
        first_part = path_parts[0]
        
        # Ignore common non-page paths
        ignore_list = ['watch', 'marketplace', 'gaming', 'groups', 'events', 'settings', 'help', 'policies']
        if first_part in ignore_list:
            return ""
        
        return first_part
        
    except Exception:
        # Fallback: simple split method
        page_id = page_id.rstrip('/')
        if "/" in page_id:
            parts = page_id.split('/')
            # Get last non-empty part
            for part in reversed(parts):
                if part and part not in ['www.facebook.com', 'facebook.com', 'm.facebook.com', 'fb.com']:
                    return part
        return page_id

@router.post("/watchlist/{id}/toggle")
async def toggle_watchlist(id: int, db: Session = Depends(get_db)):
    p = db.query(WatchlistPage).filter(WatchlistPage.id == id).first()
    if p:
        p.is_active = not p.is_active
        db.commit()
        return {"is_active": p.is_active}
    raise HTTPException(status_code=404)

@router.delete("/watchlist/{id}")
async def remove_from_watchlist(id: int, db: Session = Depends(get_db)):
    p = db.query(WatchlistPage).filter(WatchlistPage.id == id).first()
    if p:
        db.delete(p)
        db.commit()
        return {"status": "deleted"}
    raise HTTPException(status_code=404)

@router.get("/webcams")
async def get_webcams(db: Session = Depends(get_db)):
    cams = db.query(Webcam).all()
    if not cams:
        # Seed default webcams (YouTube Live Embeds from North Thailand)
        seed_cams = [
            {"name": "Doi Inthanon Viewpoint", "url": "https://www.youtube.com/embed/jfKfPfyJRdk", "lat": 18.5888, "lng": 98.4849, "category": "tourism", "zone": "north"},
            {"name": "Chiang Mai Traffic - Tha Phae", "url": "https://www.youtube.com/embed/5qap5aO4i9A", "lat": 18.7876, "lng": 98.9936, "category": "traffic", "zone": "north"},
            {"name": "Kwan Phayao Lake", "url": "https://www.youtube.com/embed/LiveVideoIdHere", "lat": 19.1666, "lng": 99.8970, "category": "water", "zone": "north"}
        ]
        for c in seed_cams:
            db.add(Webcam(name=c["name"], url=c["url"], lat=c["lat"], lng=c["lng"], category=c["category"], zone=c["zone"]))
        db.commit()
        cams = db.query(Webcam).all()
    
    return [c for c in cams if c.is_active]

@router.post("/webcams/add")
async def add_webcam(entry: WebcamSchema, db: Session = Depends(get_db)):
    new_cam = Webcam(
        name=entry.name,
        url=entry.url,
        lat=entry.lat,
        lng=entry.lng,
        zone=entry.zone,
        category=entry.category,
        is_active=entry.is_active
    )
    db.add(new_cam)
    db.commit()
    return {"status": "success", "id": new_cam.id}

@router.delete("/webcams/{id}")
async def delete_webcam(id: int, db: Session = Depends(get_db)):
    cam = db.query(Webcam).filter(Webcam.id == id).first()
    if cam:
        db.delete(cam)
        db.commit()
        return {"status": "deleted"}
    raise HTTPException(status_code=404)

@router.post("/webcams/{id}/toggle")
async def toggle_webcam(id: int, db: Session = Depends(get_db)):
    cam = db.query(Webcam).filter(Webcam.id == id).first()
    if cam:
        cam.is_active = not cam.is_active
        db.commit()
        return {"is_active": cam.is_active}
    raise HTTPException(status_code=404)
