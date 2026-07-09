"""Receipt scan Pydantic schemas."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class ItemLine(BaseModel):
    description: str
    quantity: int
    unit_price: Decimal
    total: Decimal


class ReceiptExtracted(BaseModel):
    merchant_name: str
    merchant_address: Optional[str] = None
    total: Decimal
    tax: Optional[Decimal] = None
    tip: Optional[Decimal] = None
    currency: str = "USD"
    date: date
    time: Optional[str] = None
    items: list[ItemLine] = []
    payment_method: Optional[str] = None


class DuplicateCheck(BaseModel):
    is_duplicate: bool = False
    similar_expense_ids: list[str] = []


class ReceiptScanResponse(BaseModel):
    receipt_id: str
    status: str  # processing, completed, failed
    estimated_seconds: int = 5
    poll_url: str = ""


class ReceiptStatusResponse(BaseModel):
    receipt_id: str
    status: str
    extracted: Optional[ReceiptExtracted] = None
    confidence: Optional[dict] = None
    duplicate_check: Optional[DuplicateCheck] = None


class ReceiptScanResult(BaseModel):
    merchant_name: str
    merchant_address: Optional[str] = None
    total: Decimal
    tax: Optional[Decimal] = None
    tip: Optional[Decimal] = None
    currency: str
    date: date
    items: list[dict] = []
    payment_method: Optional[str] = None
