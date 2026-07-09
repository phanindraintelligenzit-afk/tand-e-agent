"""Expense Agent tasks — OCR, categorization, duplicate detection."""

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10, acks_late=True)
def parse_receipt(self, receipt_id: str):
    """Expense Agent: OCR pipeline — Tesseract → structured extraction."""
    # In production: pulls receipt from MinIO, runs Tesseract OCR,
    # then Llama Vision for structured extraction
    pass


@celery_app.task(bind=True, max_retries=2, priority=5)
def categorize_expense(self, expense_id: str):
    """Expense Agent: ML-based merchant normalization and category assignment."""
    pass


@celery_app.task(bind=True, max_retries=2, priority=3)
def detect_duplicate_expense(self, expense_id: str):
    """Expense Agent: Check for duplicate receipts/expenses."""
    pass