"""Trip API endpoints."""

import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.core.security import get_current_user
from app.models.trip import Trip
from app.models.user import User
from app.schemas.trip import TripCreate, TripResponse

router = APIRouter()


@router.post("", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
async def create_trip(
    payload: TripCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new trip request."""
    trip = Trip(
        company_id=current_user.company_id,
        user_id=current_user.id,
        name=payload.name,
        purpose=payload.purpose,
        status="planned",
        start_date=payload.start_date,
        end_date=payload.end_date,
        origin=payload.origin,
        destination=payload.destination,
        budget_amount=payload.budget_amount,
        budget_currency=payload.budget_currency,
        created_by=current_user.id,
    )
    db.add(trip)
    await db.commit()
    await db.refresh(trip)
    return TripResponse.model_validate(trip)


@router.get("", response_model=list[TripResponse])
async def list_trips(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List trips."""
    query = select(Trip).where(Trip.company_id == current_user.company_id, Trip.deleted_at.is_(None))
    if status_filter:
        query = query.where(Trip.status == status_filter)
    query = query.order_by(Trip.created_at.desc())
    result = await db.execute(query)
    trips = list(result.scalars().all())
    return [TripResponse.model_validate(t) for t in trips]


@router.get("/{trip_id}", response_model=TripResponse)
async def get_trip(
    trip_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single trip."""
    result = await db.execute(
        select(Trip).where(Trip.id == trip_id, Trip.company_id == current_user.company_id)
    )
    trip = result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return TripResponse.model_validate(trip)