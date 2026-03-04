from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta

from ..database import get_db, Alert
from ..models.schemas import AlertResponse

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("/", response_model=List[AlertResponse])
async def get_alerts(
    province: Optional[str] = Query(None, description="Filter by province"),
    alert_type: Optional[str] = Query(None, description="Filter by type (disaster, health, security)"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    active_only: bool = Query(True, description="Only return active alerts"),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get alerts with optional filters"""
    query = db.query(Alert)
    
    if province:
        query = query.filter(Alert.province == province)
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    if severity:
        query = query.filter(Alert.severity == severity)
    if active_only:
        query = query.filter(Alert.is_active == True)
    
    query = query.order_by(desc(Alert.created_at))
    alerts = query.limit(limit).all()
    
    return alerts


@router.get("/active", response_model=List[AlertResponse])
async def get_active_alerts(
    province: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get currently active alerts"""
    query = db.query(Alert).filter(Alert.is_active == True)
    
    if province:
        query = query.filter(Alert.province == province)
    
    alerts = query.order_by(
        Alert.severity,
        desc(Alert.created_at)
    ).all()
    
    return alerts


@router.get("/critical")
async def get_critical_alerts(
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db)
):
    """Get critical alerts from recent hours"""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    
    alerts = db.query(Alert)\
        .filter(Alert.severity == "critical")\
        .filter(Alert.created_at >= cutoff)\
        .order_by(desc(Alert.created_at))\
        .all()
    
    return alerts


@router.get("/map-markers")
async def get_alert_markers(
    active_only: bool = Query(True),
    db: Session = Depends(get_db)
):
    """Get alert markers for map display"""
    query = db.query(Alert).filter(
        Alert.latitude.isnot(None),
        Alert.longitude.isnot(None)
    )
    
    if active_only:
        query = query.filter(Alert.is_active == True)
    
    alerts = query.order_by(desc(Alert.created_at)).all()
    
    markers = []
    for alert in alerts:
        markers.append({
            "id": alert.id,
            "type": "alert",
            "lat": alert.latitude,
            "lng": alert.longitude,
            "title": alert.title,
            "severity": alert.severity,
            "category": alert.alert_type,
            "province": alert.province,
            "timestamp": alert.created_at.isoformat() if alert.created_at else None
        })
    
    return markers


@router.post("/create")
async def create_alert(
    title: str,
    description: str,
    alert_type: str,
    severity: str,
    province: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """Create a new alert (for admin use)"""
    alert = Alert(
        title=title,
        description=description,
        alert_type=alert_type,
        severity=severity,
        province=province,
        latitude=latitude,
        longitude=longitude,
        is_active=True
    )
    
    db.add(alert)
    db.commit()
    db.refresh(alert)
    
    return alert


@router.post("/{alert_id}/resolve")
async def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """Mark an alert as resolved"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_active = False
    alert.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(alert)
    
    return {"message": "Alert resolved", "alert": alert}


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert_detail(alert_id: int, db: Session = Depends(get_db)):
    """Get detailed information about a specific alert"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
