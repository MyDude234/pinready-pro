import os

from celery import Celery
from celery.schedules import crontab

from app.config import get_settings

s = get_settings()
redis_url = s.redis_url

celery_app = Celery(
    "pinready",
    broker=redis_url,
    backend=redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.beat_schedule = {
    "scheduler-tick-every-minute": {
        "task": "app.worker.tasks.scheduler_tick",
        "schedule": crontab(minute="*"),
    },
}

# Allow override from env for testing
if os.environ.get("CELERY_BEAT_DISABLED") == "1":
    celery_app.conf.beat_schedule = {}

import app.worker.tasks  # noqa: E402, I001 — register task modules
