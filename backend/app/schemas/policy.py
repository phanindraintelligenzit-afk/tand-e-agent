"""Policy Pydantic schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PolicyCreate(BaseModel):
    name: str = Field(max_length=255)
    description: Optional[str] = None
    policy_type: str = Field(max_length=64)
    scope: dict = {}
    conditions: dict = {}
    action: dict = {}
    priority: int = 100
    enabled: bool = True


class PolicyResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    policy_type: str
    scope: dict
    conditions: dict
    action: dict
    priority: int
    enabled: bool
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PolicyViolation(BaseModel):
    policy_id: str
    rule_name: str
    severity: str
    message: str


class PolicyCheckResult(BaseModel):
    passed: bool
    violations: list[PolicyViolation] = []
    requires_approval: bool = False
    approval_chain: list[str] = []


class PolicyValidateRequest(BaseModel):
    amount: float
    category: str
    currency: str = "USD"
    merchant: str = ""
    employee_level: str = "junior"
    region: str = "US"
