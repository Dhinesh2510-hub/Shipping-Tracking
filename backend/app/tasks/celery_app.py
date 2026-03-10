from celery import Celery
from ..config import settings

celery_app = Celery(
    "worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "poll-shipments-every-30-seconds": {
            "task": "app.tasks.shipment_tasks.poll_all_shipments",
            "schedule": 30.0,
        },
    }
)

# Import tasks to ensure they are registered
from . import shipment_tasks, notification_tasks

# Auto-discover tasks (optional if imported, but good for future ones named tasks.py)
celery_app.autodiscover_tasks(["app.tasks"])
