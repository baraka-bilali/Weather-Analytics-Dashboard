import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.weather.models import TaskExecution

logger = logging.getLogger(__name__)


@receiver(post_save, sender=TaskExecution)
def log_task_status_change(sender, instance, **kwargs):
    logger.info(
        "TaskExecution %s [%s] -> %s (report #%s)",
        instance.celery_task_id,
        instance.task_type,
        instance.status,
        instance.report_id,
    )
