"""Celery application configuration."""

from celery import Celery

from app.config import settings

celery_app = Celery(
    "tand_e",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.expense_tasks",
        "app.tasks.policy_tasks",
        "app.tasks.reimbursement_tasks",
        "app.tasks.audit_tasks",
        "app.tasks.travel_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    task_soft_time_limit=3000,
    worker_max_tasks_per_child=200,
    task_default_queue="default",
    task_queues={
        "default": {"exchange": "default", "routing_key": "default"},
        "high": {"exchange": "high", "routing_key": "high"},
        "low": {"exchange": "low", "routing_key": "low"},
    },
    task_default_priority=5,
    task_queue_max_priority=10,
    worker_prefetch_multiplier=1,
    result_expires=3600,
    beat_schedule={
        "run-fraud-detection-hourly": {
            "task": "app.tasks.audit_tasks.run_fraud_detection",
            "schedule": 3600.0,
            "args": (),
        },
        "weekly-compliance-report": {
            "task": "app.tasks.audit_tasks.generate_weekly_compliance_report",
            "schedule": {"crontab": "0 6 * * 1"},
            "args": (),
        },
    },
)