"""API v1 router — combines all endpoint modules."""

from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.expenses import router as expenses_router
from app.api.v1.receipts import router as receipts_router
from app.api.v1.policies import router as policies_router
from app.api.v1.reimbursements import router as reimbursements_router
from app.api.v1.trips import router as trips_router
from app.api.v1.audit import router as audit_router
from app.api.v1.admin import router as admin_router

router = APIRouter(prefix="/api/v1")

router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(expenses_router, prefix="/expenses", tags=["Expenses"])
router.include_router(receipts_router, prefix="/receipts", tags=["Receipts"])
router.include_router(policies_router, prefix="/policies", tags=["Policies"])
router.include_router(reimbursements_router, prefix="/reimbursements", tags=["Reimbursements"])
router.include_router(trips_router, prefix="/trips", tags=["Trips"])
router.include_router(audit_router, prefix="/audit", tags=["Audit"])
router.include_router(admin_router, prefix="/admin", tags=["Admin"])