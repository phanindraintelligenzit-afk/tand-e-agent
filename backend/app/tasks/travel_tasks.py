"""Travel Booking Agent tasks."""

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def search_travel_options(self, trip_id: str):
    """Travel Booking Agent: Query travel APIs for options."""
    pass


@celery_app.task(bind=True, max_retries=2, priority=7)
def book_itinerary(self, trip_id: str, booking_data: dict):
    """Travel Booking Agent: Execute booking on chosen provider."""
    pass