"""Expense CRUD API endpoints."""

import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.dependencies import get_db
from app.core.security import get_current_user
from app.core.events import publish_event
from app.core.pagination import paginate, decode_cursor
from app.models.expense import Expense
from app.models.user import User
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseResponse,
    ExpenseUpdate,
    ExpenseListResponse,
    ExpenseStatus,
)

router = APIRouter()


@router.post("", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    payload: ExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new expense."""
    expense = Expense(
        company_id=current_user.company_id,
        user_id=current_user.id,
        amount=payload.amount,
        currency=payload.currency,
        category=payload.category.value,
        merchant=payload.merchant,
        description=payload.description,
        expense_date=payload.date,
        project_id=payload.project_id,
        cost_center=payload.cost_center,
        trip_id=payload.trip_id,
        receipt_id=payload.receipt_id,
        status="pending_policy_check",
        created_by=current_user.id,
    )
    db.add(expense)
    await db.commit()
    await db.refresh(expense)

    # Publish event for async policy check
    await publish_event(
        event_type="expense.created",
        data={"expense_id": str(expense.id), "amount": float(payload.amount), "category": payload.category.value, "merchant": payload.merchant},
        company_id=str(current_user.company_id),
        actor_id=str(current_user.id),
    )

    return ExpenseResponse(
        id=str(expense.id),
        status=expense.status,
        amount=expense.amount,
        currency=expense.currency,
        category=expense.category,
        merchant=expense.merchant,
        expense_date=expense.expense_date,
        created_by=str(expense.created_by),
        created_at=expense.created_at,
        updated_at=expense.updated_at,
    )


@router.get("", response_model=ExpenseListResponse)
async def list_expenses(
    status_filter: Optional[str] = Query(None, alias="status"),
    category: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    merchant: Optional[str] = None,
    cursor: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List expenses with filters and cursor pagination."""
    query = select(Expense).where(
        Expense.company_id == current_user.company_id,
        Expense.deleted_at.is_(None),
    )

    if status_filter:
        query = query.where(Expense.status == status_filter)
    if category:
        query = query.where(Expense.category == category)
    if date_from:
        query = query.where(Expense.expense_date >= date_from)
    if date_to:
        query = query.where(Expense.expense_date <= date_to)
    if merchant:
        query = query.where(Expense.merchant.ilike(f"%{merchant}%"))

    # Apply cursor
    if cursor:
        cursor_val = decode_cursor(cursor)
        if cursor_val:
            query = query.where(Expense.created_at < cursor_val)

    query = query.order_by(Expense.created_at.desc()).limit(limit + 1)

    result = await db.execute(query)
    expenses = list(result.scalars().all())

    items, next_cursor = paginate(
        [ExpenseResponse(
            id=str(e.id), status=e.status, amount=e.amount, currency=e.currency,
            category=e.category, merchant=e.merchant, expense_date=e.expense_date,
            description=e.description, created_by=str(e.created_by),
            created_at=e.created_at, updated_at=e.updated_at,
        ) for e in expenses[:limit]],
        cursor_field="created_at",
        limit=limit,
    )

    total_query = select(func.count()).select_from(Expense).where(
        Expense.company_id == current_user.company_id,
        Expense.deleted_at.is_(None),
    )
    if status_filter:
        total_query = total_query.where(Expense.status == status_filter)
    total_result = await db.execute(total_query)
    total = total_result.scalar()

    return ExpenseListResponse(items=items, next_cursor=next_cursor, total=total or 0)


@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single expense by ID."""
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.company_id == current_user.company_id,
            Expense.deleted_at.is_(None),
        )
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    return ExpenseResponse(
        id=str(expense.id), status=expense.status, amount=expense.amount,
        currency=expense.currency, category=expense.category,
        merchant=expense.merchant, description=expense.description,
        expense_date=expense.expense_date, created_by=str(expense.created_by),
        created_at=expense.created_at, updated_at=expense.updated_at,
        policy_check_result=expense.policy_check_result,
    )


@router.patch("/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: uuid.UUID,
    payload: ExpenseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an expense (policy re-checked async)."""
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.company_id == current_user.company_id,
            Expense.deleted_at.is_(None),
        )
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(expense, field, value)

    expense.updated_by = current_user.id
    if any(f in update_data for f in ("amount", "category", "merchant")):
        expense.status = "pending_policy_check"

    await db.commit()
    await db.refresh(expense)

    return ExpenseResponse(
        id=str(expense.id), status=expense.status, amount=expense.amount,
        currency=expense.currency, category=expense.category,
        merchant=expense.merchant, description=expense.description,
        expense_date=expense.expense_date, created_by=str(expense.created_by),
        created_at=expense.created_at, updated_at=expense.updated_at,
    )


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def soft_delete_expense(
    expense_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Soft-delete an expense."""
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.company_id == current_user.company_id,
            Expense.deleted_at.is_(None),
        )
    )
    expense = result.scalar_one_or_none()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    expense.deleted_at = func.now()
    expense.updated_by = current_user.id
    await db.commit()