"""
Memory Log System - บันทึกประวัติการ Crawl/Scrape ลง Memory
ใช้สำหรับติดตามย้อนหลังและ Debug
"""

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, field, asdict
from threading import Lock
import json
from loguru import logger


@dataclass
class LogEntry:
    """รายการบันทึกการ Crawl/Scrape"""
    timestamp: datetime
    source_type: str  # 'facebook', 'rss', 'youtube', etc.
    source_name: str  # ชื่อแหล่งที่มา เช่น 'thairath', 'khaosod'
    action: str  # 'crawl', 'scrape', 'fetch'
    status: str  # 'success', 'error', 'warning', 'pending'
    posts_count: int = 0
    posts: List[Dict] = field(default_factory=list)  # เก็บโพสต์ทั้งหมด
    message: str = ""
    error_details: Optional[str] = None
    duration_ms: Optional[float] = None
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "source_type": self.source_type,
            "source_name": self.source_name,
            "action": self.action,
            "status": self.status,
            "posts_count": self.posts_count,
            "posts": self.posts[:5] if self.posts else [],  # ส่งคืนแค่ 5 โพสต์แรก
            "total_posts": len(self.posts),
            "message": self.message,
            "error_details": self.error_details,
            "duration_ms": self.duration_ms
        }


class MemoryLog:
    """
    In-Memory Log System สำหรับเก็บประวัติการ Crawl/Scrape
    - เก็บข้อมูลใน RAM (ไม่ต้องใช้ Database)
    - จำกัดจำนวน Log (ลบเก่าออกเมื่อเกิน limit)
    - Thread-safe
    """
    
    def __init__(self, max_entries: int = 1000):
        self.max_entries = max_entries
        self._logs: List[LogEntry] = []
        self._lock = Lock()
        
    def add_log(self, entry: LogEntry):
        """เพิ่ม Log entry ใหม่"""
        with self._lock:
            self._logs.append(entry)
            
            # ลบ Log เก่าถ้าเกิน limit
            if len(self._logs) > self.max_entries:
                removed = len(self._logs) - self.max_entries
                self._logs = self._logs[-self.max_entries:]
                logger.debug(f"MemoryLog: Removed {removed} old entries")
    
    def log_crawl(self, 
                  source_type: str,
                  source_name: str,
                  posts: List[Dict],
                  status: str = "success",
                  message: str = "",
                  error_details: Optional[str] = None,
                  duration_ms: Optional[float] = None):
        """
        บันทึกการ Crawl แบบสะดวก
        
        Example:
            log.log_crawl(
                source_type="facebook",
                source_name="thairath",
                posts=[{"content": "...", "url": "..."}],
                status="success",
                posts_count=len(posts)
            )
        """
        entry = LogEntry(
            timestamp=datetime.utcnow(),
            source_type=source_type,
            source_name=source_name,
            action="crawl",
            status=status,
            posts_count=len(posts),
            posts=posts,
            message=message or f"Crawled {len(posts)} posts from {source_name}",
            error_details=error_details,
            duration_ms=duration_ms
        )
        self.add_log(entry)
        
        # Log ไปที่ console ด้วย
        if status == "success":
            logger.info(f"[LOG] {source_type}/{source_name}: {len(posts)} posts")
        elif status == "error":
            logger.error(f"[LOG] {source_type}/{source_name}: ERROR - {error_details}")
        else:
            logger.warning(f"[LOG] {source_type}/{source_name}: {status}")
    
    def get_logs(self, 
                 source_type: Optional[str] = None,
                 source_name: Optional[str] = None,
                 status: Optional[str] = None,
                 limit: int = 100,
                 hours: Optional[int] = None) -> List[Dict]:
        """
        ดึง Log ย้อนหลัง
        
        Args:
            source_type: กรองตามประเภท (facebook, rss, youtube)
            source_name: กรองตามชื่อแหล่งที่มา
            status: กรองตามสถานะ (success, error, warning)
            limit: จำนวนสูงสุด
            hours: ดึงย้อนหลังกี่ชั่วโมง (None = ทั้งหมด)
        """
        with self._lock:
            logs = self._logs.copy()
        
        # กรองตามเวลา
        if hours:
            cutoff = datetime.utcnow() - timedelta(hours=hours)
            logs = [log for log in logs if log.timestamp >= cutoff]
        
        # กรองตาม source_type
        if source_type:
            logs = [log for log in logs if log.source_type == source_type]
        
        # กรองตาม source_name
        if source_name:
            logs = [log for log in logs if log.source_name == source_name]
        
        # กรองตาม status
        if status:
            logs = [log for log in logs if log.status == status]
        
        # เรียงจากใหม่ไปเก่า และ limit
        logs = sorted(logs, key=lambda x: x.timestamp, reverse=True)[:limit]
        
        return [log.to_dict() for log in logs]
    
    def get_stats(self, hours: int = 24) -> Dict:
        """ดึงสถิติการ Crawl"""
        logs = self.get_logs(hours=hours, limit=1000)
        
        if not logs:
            return {
                "total_crawls": 0,
                "total_posts": 0,
                "success_rate": 0,
                "sources": {},
                "errors": 0
            }
        
        total_posts = sum(log.get("posts_count", 0) for log in logs)
        success_logs = [log for log in logs if log["status"] == "success"]
        error_logs = [log for log in logs if log["status"] == "error"]
        
        # จัดกลุ่มตามแหล่งที่มา
        sources = {}
        for log in logs:
            key = f"{log['source_type']}/{log['source_name']}"
            if key not in sources:
                sources[key] = {"count": 0, "posts": 0, "errors": 0}
            sources[key]["count"] += 1
            sources[key]["posts"] += log.get("posts_count", 0)
            if log["status"] == "error":
                sources[key]["errors"] += 1
        
        return {
            "period_hours": hours,
            "total_crawls": len(logs),
            "total_posts": total_posts,
            "success_count": len(success_logs),
            "error_count": len(error_logs),
            "success_rate": round(len(success_logs) / len(logs) * 100, 1),
            "sources": sources,
            "latest_crawl": logs[0]["timestamp"] if logs else None
        }
    
    def get_latest_by_source(self, source_type: str, source_name: str) -> Optional[Dict]:
        """ดึง Log ล่าสุดของแหล่งที่มาเฉพาะ"""
        logs = self.get_logs(source_type=source_type, source_name=source_name, limit=1)
        return logs[0] if logs else None
    
    def clear_old_logs(self, hours: int = 24):
        """ลบ Log เก่าที่เกินกำหนด"""
        with self._lock:
            cutoff = datetime.utcnow() - timedelta(hours=hours)
            old_count = len(self._logs)
            self._logs = [log for log in self._logs if log.timestamp >= cutoff]
            removed = old_count - len(self._logs)
            logger.info(f"MemoryLog: Cleared {removed} old logs")
            return removed
    
    def export_to_json(self, filepath: str, hours: Optional[int] = None):
        """Export Log เป็นไฟล์ JSON"""
        logs = self.get_logs(hours=hours, limit=self.max_entries)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                "exported_at": datetime.utcnow().isoformat(),
                "total_entries": len(logs),
                "logs": logs
            }, f, ensure_ascii=False, indent=2)
        logger.info(f"MemoryLog: Exported {len(logs)} entries to {filepath}")


# Global instance
_memory_log = MemoryLog(max_entries=2000)


def get_memory_log() -> MemoryLog:
    """Get global MemoryLog instance"""
    return _memory_log


def log_crawl(source_type: str, source_name: str, posts: List[Dict], **kwargs):
    """ฟังก์ชันสะดวกสำหรับบันทึก Log"""
    _memory_log.log_crawl(source_type, source_name, posts, **kwargs)


def get_logs(**kwargs) -> List[Dict]:
    """ฟังก์ชันสะดวกสำหรับดึง Log"""
    return _memory_log.get_logs(**kwargs)


def get_stats(hours: int = 24) -> Dict:
    """ฟังก์ชันสะดวกสำหรับดึงสถิติ"""
    return _memory_log.get_stats(hours)


# Helper function for timing
def timed_crawl_log(source_type: str, source_name: str):
    """
    Decorator/Context manager สำหรับจับเวลาและ Log อัตโนมัติ
    
    Usage:
        with timed_crawl_log("facebook", "thairath") as log:
            posts = crawl_facebook()
            log.posts = posts
    """
    class TimedLog:
        def __init__(self):
            self.posts = []
            self.status = "success"
            self.message = ""
            self.error = None
            
        def __enter__(self):
            self.start_time = datetime.utcnow()
            return self
            
        def __exit__(self, exc_type, exc_val, exc_tb):
            duration = (datetime.utcnow() - self.start_time).total_seconds() * 1000
            
            if exc_type:
                self.status = "error"
                self.error = str(exc_val)
                self.message = f"Error: {exc_val}"
            elif not self.posts:
                self.status = "warning"
                self.message = self.message or "No posts found"
            else:
                self.message = self.message or f"Successfully crawled {len(self.posts)} posts"
            
            _memory_log.log_crawl(
                source_type=source_type,
                source_name=source_name,
                posts=self.posts,
                status=self.status,
                message=self.message,
                error_details=self.error,
                duration_ms=duration
            )
            
            # Don't suppress exception
            return False
    
    return TimedLog()
