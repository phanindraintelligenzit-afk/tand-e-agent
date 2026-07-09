"""Reimbursement Agent tasks."""

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60, priority=9)
def process_reimbursement_batch(self, reimbursement_id: str):
    """Reimbursement Agent: Submit to payment gateway."""
    pass


@celery_app.task(bind=True, max_retries=2)
def sync_reimbursement_to_erp(self, reimbursement_id: str):
    """Reimbursement Agent: Sync to ERP system."""
    pass