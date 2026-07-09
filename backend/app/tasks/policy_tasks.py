"""Policy Enforcement Agent tasks."""

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=2, priority=8)
def check_expense_policy(self, expense_id: str):
    """Policy Enforcement Agent: Run expense through all active policy rules."""
    pass