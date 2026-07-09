"""Trip Pydantic schemas."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class TripCreate(BaseModel):
    name: str
    purpose: Optional[str] = None
    start_date: date
    end_date: date
    origin: Optional[str] = None
    destination: Optional[str] = None
    budget_amount: Optional[Decimal] = None
    budget_currency: str = "USD"


class TripResponse(BaseModel):
    id: str
    name: str
    purpose: Optional[str] = None
    status: str
    start_date: date
    end_date: date
    origin: Optional[str] = None
    destination: Optional[str] = None
    budget_amount: Optional[Decimal] = None
    actual_spend: Optional[Decimal] = None
    booking_status: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True