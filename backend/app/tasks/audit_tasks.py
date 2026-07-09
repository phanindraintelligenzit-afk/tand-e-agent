"""Audit Trail Agent tasks — fraud detection, compliance reports."""

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=2, priority=2)
def run_fraud_detection(self, company_id: str = "", batch_size: int = 100):
    """Audit Trail Agent: ML-based fraud/anomaly detection on recent expenses."""
    pass


@celery_app.task(bind=True, max_retries=2)
def generate_weekly_compliance_report(self, company_id: str = ""):
    """Audit Trail Agent: Generate weekly compliance report."""
    pass


@celery_app.task(bind=True, max_retries=2, priority=1)
def audit_log_cleanup(self, retention_days: int = 365):
    """Audit Trail Agent: Archive old audit logs to cold storage."""
    pass