"""Reimbursement Pydantic schemas."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class ReimbursementCreate(BaseModel):
    expense_ids: list[str]
    total_amount: Decimal = Field(..., decimal_places=2, max_digits=14)
    currency: str = "USD"
    employee_id: str
    payment_method: str = "manual"
    notes: Optional[str] = None


class ReimbursementResponse(BaseModel):
    id: str
    status: str
    total_amount: Decimal
    currency: str
    payment_method: str
    employee_id: str
    expense_ids: list[str] = []
    created_at: datetime
    updated_at: datetime
    erp_synced: bool = False

    class Config:
        from_attributes = True


class ReimbursementBatchResponse(BaseModel):
    id: str
    expense_ids: list[str]
    total_amount: Decimal
    currency: str
    employee_id: str
    payment_method: str
    status: str
    scheduled_date: Optional[date] = None
