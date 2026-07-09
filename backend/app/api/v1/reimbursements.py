"""Reimbursement API endpoints."""

import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.core.security import get_current_user, require_role
from app.models.reimbursement import Reimbursement
from app.models.expense_reimbursement import ExpenseReimbursement
from app.models.expense import Expense
from app.models.user import User
from app.schemas.reimbursement import ReimbursementCreate, ReimbursementResponse

router = APIRouter()


@router.post("", response_model=ReimbursementResponse, status_code=status.HTTP_201_CREATED)
async def create_reimbursement_batch(
    payload: ReimbursementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a reimbursement batch from approved expenses."""
    # Validate all expenses exist and are approved
    for eid in payload.expense_ids:
        result = await db.execute(
            select(Expense).where(
                Expense.id == eid,
                Expense.company_id == current_user.company_id,
            )
        )
        expense = result.scalar_one_or_none()
        if not expense:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Expense {eid} not found")
        if expense.status != "approved":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Expense {eid} is not approved")

    reimbursement = Reimbursement(
        company_id=current_user.company_id,
        user_id=current_user.id,
        batch_name=f"Reimbursement Batch {uuid.uuid4().hex[:8].upper()}",
        status="pending",
        total_amount=payload.total_amount,
        currency=payload.currency,
        payment_method=payload.payment_method,
        requested_date=date.today(),
        created_by=current_user.id,
        notes=payload.notes,
    )
    db.add(reimbursement)
    await db.flush()

    # Link expenses to reimbursement
    for eid in payload.expense_ids:
        er = ExpenseReimbursement(
            expense_id=uuid.UUID(eid),
            reimbursement_id=reimbursement.id,
            amount=payload.total_amount / len(payload.expense_ids),
        )
        db.add(er)
        # Update expense status
        exp_result = await db.execute(select(Expense).where(Expense.id == eid))
        expense = exp_result.scalar_one()
        expense.status = "reimbursed"
        expense.reimbursed_at = func.now()

    await db.commit()
    await db.refresh(reimbursement)

    return ReimbursementResponse(
        id=str(reimbursement.id),
        status=reimbursement.status,
        total_amount=reimbursement.total_amount,
        currency=reimbursement.currency,
        payment_method=reimbursement.payment_method,
        employee_id=str(reimbursement.user_id),
        expense_ids=payload.expense_ids,
        created_at=reimbursement.created_at,
        updated_at=reimbursement.updated_at,
    )


@router.get("", response_model=list[ReimbursementResponse])
async def list_reimbursements(
    status_filter: Optional[str] = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List reimbursements."""
    query = select(Reimbursement).where(
        Reimbursement.company_id == current_user.company_id,
    )
    if status_filter:
        query = query.where(Reimbursement.status == status_filter)
    query = query.order_by(Reimbursement.created_at.desc())

    result = await db.execute(query)
    reimbursements = list(result.scalars().all())

    responses = []
    for r in reimbursements:
        # Get linked expense IDs
        er_result = await db.execute(
            select(ExpenseReimbursement).where(ExpenseReimbursement.reimbursement_id == r.id)
        )
        expense_ids = [str(er.expense_id) for er in er_result.scalars().all()]
        responses.append(ReimbursementResponse(
            id=str(r.id),
            status=r.status,
            total_amount=r.total_amount,
            currency=r.currency,
            payment_method=r.payment_method,
            employee_id=str(r.user_id),
            expense_ids=expense_ids,
            created_at=r.created_at,
            updated_at=r.updated_at,
            erp_synced=r.erp_synced,
        ))
    return responses


@router.get("/{reimbursement_id}", response_model=ReimbursementResponse)
async def get_reimbursement(
    reimbursement_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single reimbursement."""
    result = await db.execute(
        select(Reimbursement).where(
            Reimbursement.id == reimbursement_id,
            Reimbursement.company_id == current_user.company_id,
        )
    )
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reimbursement not found")

    er_result = await db.execute(
        select(ExpenseReimbursement).where(ExpenseReimbursement.reimbursement_id == r.id)
    )
    expense_ids = [str(er.expense_id) for er in er_result.scalars().all()]

    return ReimbursementResponse(
        id=str(r.id),
        status=r.status,
        total_amount=r.total_amount,
        currency=r.currency,
        payment_method=r.payment_method,
        employee_id=str(r.user_id),
        expense_ids=expense_ids,
        created_at=r.created_at,
        updated_at=r.updated_at,
        erp_synced=r.erp_synced,
    )


@router.post("/{reimbursement_id}/approve", response_model=ReimbursementResponse)
async def approve_reimbursement(
    reimbursement_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("finance_admin")),
):
    """Approve a reimbursement batch."""
    result = await db.execute(
        select(Reimbursement).where(
            Reimbursement.id == reimbursement_id,
            Reimbursement.company_id == current_user.company_id,
        )
    )
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reimbursement not found")
    r.status = "approved"
    r.approved_by = current_user.id
    r.approved_at = func.now()
    await db.commit()
    await db.refresh(r)
    return await get_reimbursement(reimbursement_id, db, current_user)


@router.post("/{reimbursement_id}/process", response_model=ReimbursementResponse)
async def process_reimbursement(
    reimbursement_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("finance_admin")),
):
    """Mark reimbursement as processed (manual payment)."""
    result = await db.execute(
        select(Reimbursement).where(
            Reimbursement.id == reimbursement_id,
            Reimbursement.company_id == current_user.company_id,
        )
    )
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reimbursement not found")
    r.status = "completed"
    r.processed_at = func.now()
    r.completed_at = func.now()
    await db.commit()
    await db.refresh(r)
    return await get_reimbursement(reimbursement_id, db, current_user)