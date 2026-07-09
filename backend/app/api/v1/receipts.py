"""Receipt upload and scan API endpoints."""

import hashlib
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.core.security import get_current_user
from app.core.storage import upload_file, get_presigned_url
from app.models.receipt import Receipt
from app.models.user import User
from app.schemas.receipt import ReceiptScanResponse

router = APIRouter()


@router.post("/scan", response_model=ReceiptScanResponse, status_code=status.HTTP_201_CREATED)
async def scan_receipt(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a receipt image and trigger async OCR pipeline."""
    file_data = await file.read()
    content_hash = hashlib.sha256(file_data).hexdigest()

    # Check for duplicate by content hash
    result = await db.execute(
        select(Receipt).where(
            Receipt.content_hash == content_hash,
            Receipt.company_id == current_user.company_id,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return ReceiptScanResponse(
            receipt_id=str(existing.id),
            status="completed",
            estimated_seconds=0,
            poll_url=f"/api/v1/receipts/{existing.id}/status",
        )

    # Upload to MinIO/S3
    storage_path = await upload_file(
        file_data,
        file.filename or "receipt.jpg",
        file.content_type or "image/jpeg",
    )

    receipt = Receipt(
        company_id=current_user.company_id,
        user_id=current_user.id,
        filename=file.filename or "receipt.jpg",
        mime_type=file.content_type or "image/jpeg",
        file_size_bytes=len(file_data),
        storage_path=storage_path,
        content_hash=content_hash,
        ocr_status="pending",
    )
    db.add(receipt)
    await db.commit()
    await db.refresh(receipt)

    # In production, trigger async OCR Celery task here
    # parse_receipt.delay(str(receipt.id))

    return ReceiptScanResponse(
        receipt_id=str(receipt.id),
        status="processing",
        estimated_seconds=5,
        poll_url=f"/api/v1/receipts/{receipt.id}/status",
    )


@router.get("/{receipt_id}/status", response_model=ReceiptScanResponse)
async def get_receipt_status(
    receipt_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Poll OCR processing status."""
    result = await db.execute(
        select(Receipt).where(
            Receipt.id == receipt_id,
            Receipt.company_id == current_user.company_id,
        )
    )
    receipt = result.scalar_one_or_none()
    if not receipt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Receipt not found")
    return ReceiptScanResponse(
        receipt_id=str(receipt.id),
        status=receipt.ocr_status,
        estimated_seconds=0,
        poll_url=f"/api/v1/receipts/{receipt.id}/status",
    )