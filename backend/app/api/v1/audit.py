"""Audit log query and compliance report API endpoints."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.core.security import get_current_user, require_role
from app.models.audit_log import AuditLog
from app.models.fraud_anomaly import FraudAnomaly
from app.models.user import User

router = APIRouter()


@router.get("/logs")
async def query_audit_logs(
    entity_type: Optional[str] = Query(None),
    entity_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("auditor")),
):
    """Query audit logs with filters."""
    query = select(AuditLog).where(AuditLog.company_id == current_user.company_id)
    if entity_type:
        query = query.where(AuditLog.entity_type == entity_type)
    if entity_id:
        query = query.where(AuditLog.entity_id == entity_id)
    if action:
        query = query.where(AuditLog.action == action)
    query = query.order_by(desc(AuditLog.created_at)).limit(limit)

    result = await db.execute(query)
    logs = list(result.scalars().all())
    return [
        {
            "id": str(log.id),
            "entity_type": log.entity_type,
            "entity_id": str(log.entity_id),
            "action": log.action,
            "actor_id": str(log.actor_id) if log.actor_id else None,
            "changes": log.changes,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]


@router.get("/anomalies")
async def list_anomalies(
    severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("auditor")),
):
    """List fraud anomalies detected by ML/rules engine."""
    query = select(FraudAnomaly).where(FraudAnomaly.company_id == current_user.company_id)
    if severity:
        query = query.where(FraudAnomaly.severity == severity)
    if status:
        query = query.where(FraudAnomaly.status == status)
    query = query.order_by(desc(FraudAnomaly.detected_at)).limit(limit)

    result = await db.execute(query)
    anomalies = list(result.scalars().all())
    return [
        {
            "id": str(a.id),
            "entity_type": a.entity_type,
            "entity_id": str(a.entity_id),
            "anomaly_type": a.anomaly_type,
            "severity": a.severity,
            "score": a.score,
            "description": a.description,
            "status": a.status,
            "detected_at": a.detected_at.isoformat(),
        }
        for a in anomalies
    ]


@router.get("/dashboard")
async def audit_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("auditor")),
):
    """Compliance dashboard aggregates."""
    # In production, these would use materialized views
    return {
        "total_audit_events": 0,
        "open_anomalies": 0,
        "critical_anomalies": 0,
        "compliant_rate": 0.0,
    }