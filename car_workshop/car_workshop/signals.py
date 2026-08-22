import logging
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from customers.models import Customer
from vehicles.models import Vehicle
from jobcards.models import JobCard
from billing.models import Estimate, Invoice
from appointments.models import Appointment
from inventory.models import Part
from services.models import Service

from django.conf import settings
from .firebase_sync import sync_document

logger = logging.getLogger(__name__)

SYNCED_MODELS = [
    Customer,
    Vehicle,
    JobCard,
    Estimate,
    Invoice,
    Appointment,
    Part,
    Service,
]


def register_firebase_signals():
    """Connects post_save and post_delete signals for all workshop models to Firebase sync."""
    if not getattr(settings, 'FIREBASE_AUTO_SYNC', False):
        logger.info("Firebase sync is disabled (FIREBASE_AUTO_SYNC=False). Skipping signal registration.")
        return

    for model in SYNCED_MODELS:
        post_save.connect(handle_post_save, sender=model, dispatch_uid=f"firebase_save_{model.__name__}")
        post_delete.connect(handle_post_delete, sender=model, dispatch_uid=f"firebase_delete_{model.__name__}")
    logger.info(f"Registered Firebase synchronization signals for {len(SYNCED_MODELS)} models.")


def handle_post_save(sender, instance, created, **kwargs):
    if not getattr(settings, 'FIREBASE_AUTO_SYNC', False):
        return
    try:
        sync_document(instance, delete=False)
    except Exception as e:
        logger.warning(f"Failed to auto-sync {sender.__name__} (ID: {instance.pk}) to Firebase: {e}")


def handle_post_delete(sender, instance, **kwargs):
    if not getattr(settings, 'FIREBASE_AUTO_SYNC', False):
        return
    try:
        sync_document(instance, delete=True)
    except Exception as e:
        logger.warning(f"Failed to delete {sender.__name__} (ID: {instance.pk}) from Firebase: {e}")

