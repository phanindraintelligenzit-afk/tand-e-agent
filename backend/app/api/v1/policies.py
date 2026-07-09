"""Policy CRUD and validation API endpoints."""

import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.core.security import get_current_user, require_role
from app.models.policy import Policy
from app.models.user import User
from app.schemas.policy import (
    PolicyCreate,
    PolicyResponse,
    PolicyCheckResult,
    PolicyViolation,
    PolicyValidateRequest,
)

router = APIRouter()


@router.post("", response_model=PolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_policy(
    payload: PolicyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("finance_admin")),
):
    """Create a new policy rule."""
    policy = Policy(
        company_id=current_user.company_id,
        name=payload.name,
        description=payload.description,
        policy_type=payload.policy_type,
        scope=payload.scope,
        conditions=payload.conditions,
        action=payload.action,
        priority=payload.priority,
        enabled=payload.enabled,
        created_by=current_user.id,
    )
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    return PolicyResponse.model_validate(policy)


@router.get("", response_model=list[PolicyResponse])
async def list_policies(
    enabled: Optional[bool] = None,
    policy_type: Optional[str] = Query(None, alias="type"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List active policy rules."""
    query = select(Policy).where(
        Policy.company_id == current_user.company_id,
        Policy.deleted_at.is_(None),
    )
    if enabled is not None:
        query = query.where(Policy.enabled == enabled)
    if policy_type:
        query = query.where(Policy.policy_type == policy_type)
    query = query.order_by(Policy.priority, Policy.name)

    result = await db.execute(query)
    policies = list(result.scalars().all())
    return [PolicyResponse.model_validate(p) for p in policies]


@router.get("/{policy_id}", response_model=PolicyResponse)
async def get_policy(
    policy_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single policy by ID."""
    result = await db.execute(
        select(Policy).where(
            Policy.id == policy_id,
            Policy.company_id == current_user.company_id,
            Policy.deleted_at.is_(None),
        )
    )
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")
    return PolicyResponse.model_validate(policy)


@router.patch("/{policy_id}", response_model=PolicyResponse)
async def update_policy(
    policy_id: uuid.UUID,
    payload: PolicyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("finance_admin")),
):
    """Update a policy rule."""
    result = await db.execute(
        select(Policy).where(
            Policy.id == policy_id,
            Policy.company_id == current_user.company_id,
            Policy.deleted_at.is_(None),
        )
    )
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(policy, field, value)
    policy.version += 1
    policy.updated_by = current_user.id
    await db.commit()
    await db.refresh(policy)
    return PolicyResponse.model_validate(policy)


@router.delete("/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_policy(
    policy_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("finance_admin")),
):
    """Soft-delete a policy."""
    result = await db.execute(
        select(Policy).where(
            Policy.id == policy_id,
            Policy.company_id == current_user.company_id,
            Policy.deleted_at.is_(None),
        )
    )
    policy = result.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")
    policy.deleted_at = func.now()
    policy.updated_by = current_user.id
    await db.commit()


@router.post("/validate", response_model=PolicyCheckResult)
async def validate_expense(
    payload: PolicyValidateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Validate an expense against active policies (dry run)."""
    result = await db.execute(
        select(Policy).where(
            Policy.company_id == current_user.company_id,
            Policy.enabled.is_(True),
            Policy.deleted_at.is_(None),
        ).order_by(Policy.priority)
    )
    policies = list(result.scalars().all())

    violations = []
    for policy in policies:
        conditions = policy.conditions
        max_amount = conditions.get("max_amount")
        if max_amount and payload.amount > max_amount:
            violations.append(PolicyViolation(
                policy_id=str(policy.id),
                rule_name=policy.name,
                severity="warning",
                message=f"Amount ${payload.amount:.2f} exceeds policy limit of ${max_amount:.2f}",
            ))

    return PolicyCheckResult(
        passed=len(violations) == 0,
        violations=violations,
        requires_approval=len(violations) > 0,
    )