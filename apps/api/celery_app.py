"""Celery app. Long-running work (index/execute/verify) lives here, never in HTTP."""

from celery import Celery

from .config import settings

celery = Celery(
    "forgeos",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery.conf.update(task_track_started=True, task_time_limit=3600)
