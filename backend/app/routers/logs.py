"""
Memory Log API Router - ดูประวัติการ Crawl/Scrape
"""

from fastapi import APIRouter, Query
from typing import Optional, List
from datetime import datetime
from ..services.memory_log import get_memory_log, get_logs, get_stats
from ..database import get_db, SocialMediaPost
from sqlalchemy.orm import Session
from fastapi import Depends

router = APIRouter(prefix="/logs", tags=["Memory Logs"])


@router.get("/crawl")
async def get_crawl_logs(
    source_type: Optional[str] = Query(None, description="Filter by source type (facebook, rss, youtube)"),
    source_name: Optional[str] = Query(None, description="Filter by source name (thairath, khaosod, etc.)"),
    status: Optional[str] = Query(None, description="Filter by status (success, error, warning)"),
    hours: Optional[int] = Query(24, description="Get logs from last N hours"),
    limit: int = Query(100, description="Maximum number of logs")
):
    """
    ดึงประวัติการ Crawl/Scrape ย้อนหลัง
    
    Returns:
        List of crawl log entries with posts data
    """
    logs = get_logs(
        source_type=source_type,
        source_name=source_name,
        status=status,
        hours=hours,
        limit=limit
    )
    
    return {
        "status": "success",
        "count": len(logs),
        "filters": {
            "source_type": source_type,
            "source_name": source_name,
            "status": status,
            "hours": hours
        },
        "logs": logs
    }


@router.get("/crawl/stats")
async def get_crawl_stats(hours: int = Query(24, description="Statistics period in hours")):
    """
    ดึงสถิติการ Crawl ย้อนหลัง
    
    Returns:
        Statistics including total crawls, success rate, posts count
    """
    stats = get_stats(hours=hours)
    return {
        "status": "success",
        "stats": stats
    }


@router.get("/crawl/latest/{source_type}/{source_name}")
async def get_latest_crawl(source_type: str, source_name: str):
    """
    ดึงการ Crawl ล่าสุดของแหล่งที่มาเฉพาะ
    
    Example:
        GET /logs/crawl/latest/facebook/thairath
    """
    memory_log = get_memory_log()
    log = memory_log.get_latest_by_source(source_type, source_name)
    
    if not log:
        return {
            "status": "not_found",
            "message": f"No logs found for {source_type}/{source_name}"
        }
    
    return {
        "status": "success",
        "log": log
    }


@router.get("/crawl/sources")
async def get_crawl_sources():
    """
    ดึงรายการแหล่งที่มาทั้งหมดที่มี Log
    
    Returns:
        List of unique sources with last crawl time
    """
    memory_log = get_memory_log()
    logs = memory_log.get_logs(limit=1000)
    
    sources = {}
    for log in logs:
        key = f"{log['source_type']}/{log['source_name']}"
        if key not in sources:
            sources[key] = {
                "source_type": log['source_type'],
                "source_name": log['source_name'],
                "last_crawl": log['timestamp'],
                "total_crawls": 0,
                "latest_status": log['status'],
                "latest_posts_count": log.get('posts_count', 0)
            }
        sources[key]["total_crawls"] += 1
    
    return {
        "status": "success",
        "count": len(sources),
        "sources": list(sources.values())
    }


@router.get("/crawl/timeline")
async def get_crawl_timeline(
    hours: int = Query(24, description="Timeline period in hours"),
    interval: str = Query("hour", description="Grouping interval (hour, minute)")
):
    """
    ดึง Timeline การ Crawl แบ่งตามช่วงเวลา
    
    Returns:
        Timeline data for chart visualization
    """
    memory_log = get_memory_log()
    logs = memory_log.get_logs(hours=hours, limit=1000)
    
    from collections import defaultdict
    from datetime import datetime
    
    timeline = defaultdict(lambda: {"count": 0, "posts": 0, "errors": 0})
    
    for log in logs:
        ts = datetime.fromisoformat(log['timestamp'])
        if interval == "hour":
            key = ts.strftime("%Y-%m-%d %H:00")
        else:
            key = ts.strftime("%Y-%m-%d %H:%M")
        
        timeline[key]["count"] += 1
        timeline[key]["posts"] += log.get('posts_count', 0)
        if log['status'] == 'error':
            timeline[key]["errors"] += 1
    
    # Sort by time
    sorted_timeline = sorted(timeline.items())
    
    return {
        "status": "success",
        "interval": interval,
        "data": [
            {"time": k, **v} for k, v in sorted_timeline
        ]
    }


@router.get("/crawl/errors")
async def get_error_logs(
    hours: int = Query(24, description="Get errors from last N hours"),
    limit: int = Query(50)
):
    """
    ดึง Log ที่มี Error ย้อนหลัง
    
    Returns:
        List of error logs with details
    """
    logs = get_logs(status="error", hours=hours, limit=limit)
    
    return {
        "status": "success",
        "error_count": len(logs),
        "errors": [
            {
                "timestamp": log['timestamp'],
                "source": f"{log['source_type']}/{log['source_name']}",
                "message": log['message'],
                "error_details": log.get('error_details')
            }
            for log in logs
        ]
    }


@router.get("/social/detailed")
async def get_social_detailed(
    hours: Optional[int] = Query(None, description="Filter by hours"),
    db: Session = Depends(get_db)
):
    """
    ดึง Social Posts แบบละเอียดพร้อมประวัติการ Crawl
    
    Returns:
        Current posts + crawl history
    """
    # Get current posts from DB
    posts_query = db.query(SocialMediaPost)
    
    if hours:
        from datetime import datetime, timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        posts_query = posts_query.filter(SocialMediaPost.posted_at >= cutoff)
    
    posts = posts_query.order_by(SocialMediaPost.posted_at.desc()).all()
    
    # Get crawl history from memory log
    crawl_logs = get_logs(source_type="facebook", hours=hours or 24, limit=100)
    
    return {
        "status": "success",
        "posts_count": len(posts),
        "crawl_history_count": len(crawl_logs),
        "posts": [
            {
                "id": p.id,
                "platform": p.platform,
                "author": p.author,
                "content": p.content[:200] + "..." if len(p.content) > 200 else p.content,
                "url": p.url,
                "likes": p.likes,
                "posted_at": p.posted_at.isoformat() if p.posted_at else None,
                "province": p.province
            }
            for p in posts
        ],
        "crawl_history": crawl_logs[:10]  # ส่งคืนแค่ 10 รายการล่าสุด
    }
