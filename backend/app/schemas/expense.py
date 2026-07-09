"""Expense Pydantic schemas."""

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ExpenseStatus(str, Enum):
    DRAFT = "draft"
    PENDING_POLICY_CHECK = "pending_policy_check"
    FLAGGED = "flagged"
    APPROVED = "approved"
    REJECTED = "rejected"
    REIMBURSED = "reimbursed"
    CANCELLED = "cancelled"


class ExpenseCategory(str, Enum):
    MEALS = "meals"
    TRAVEL_AIR = "travel_air"
    TRAVEL_HOTEL = "travel_hotel"
    TRAVEL_CAR = "travel_car"
    TRANSPORTATION = "transportation"
    OFFICE_SUPPLIES = "office_supplies"
    SOFTWARE = "software"
    ENTERTAINMENT = "entertainment"
    PROFESSIONAL_SERVICES = "professional_services"
    OTHER = "other"


class ExpenseCreate(BaseModel):
    amount: Decimal = Field(..., decimal_places=2, max_digits=12)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    category: ExpenseCategory
    merchant: str = Field(max_length=255)
    date: date
    description: Optional[str] = Field(None, max_length=2000)
    project_id: Optional[str] = None
    cost_center: Optional[str] = None
    trip_id: Optional[str] = None
    receipt_id: Optional[str] = None
    idempotency_key: str = Field(max_length=64)


class ExpenseUpdate(BaseModel):
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    category: Optional[ExpenseCategory] = None
    merchant: Optional[str] = None
    description: Optional[str] = None
    project_id: Optional[str] = None
    cost_center: Optional[str] = None


class ExpenseResponse(BaseModel):
    id: str
    status: ExpenseStatus
    amount: Decimal
    currency: str
    category: str
    merchant: str
    description: Optional[str] = None
    expense_date: date
    receipt_url: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: datetime
    policy_check_result: Optional[dict] = None

    class Config:
        from_attributes = True


class ExpenseListResponse(BaseModel):
    items: list[ExpenseResponse]
    next_cursor: Optional[str] = None
    total: int
