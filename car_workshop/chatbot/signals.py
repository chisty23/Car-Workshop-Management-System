import os

from django.apps import apps
from django.db.models.signals import m2m_changed, post_delete, post_migrate, post_save
from django.dispatch import receiver

from billing.models import Estimate, Invoice, InvoiceLine
from customers.models import Customer
from inventory.models import Part, StockMovement
from jobcards.models import JobCard, JobCardStatusLog
from services.models import Service
from vehicles.models import Vehicle

from car_workshop.demo import is_demo_mode

from .knowledge import rebuild_knowledge_base, delete_instance, sync_instance


def _knowledge_sync_enabled():
    """Skip per-save knowledge indexing when DISABLE_KNOWLEDGE_SYNC is set.

    Bulk imports (e.g. ``seed_default_data`` during deployment) are far faster
    when this expensive per-save signal is off; the knowledge base is rebuilt
    separately by the ``post_migrate`` hook / ``reindex_chatbot_knowledge``.
    """
    return os.getenv('DISABLE_KNOWLEDGE_SYNC', '').lower() not in ('true', '1', 't')


@receiver(post_save, sender=Customer)
@receiver(post_save, sender=Vehicle)
@receiver(post_save, sender=JobCard)
@receiver(post_save, sender=Service)
@receiver(post_save, sender=Part)
@receiver(post_save, sender=Invoice)
@receiver(post_save, sender=Estimate)
@receiver(post_save, sender=InvoiceLine)
@receiver(post_save, sender=StockMovement)
@receiver(post_save, sender=JobCardStatusLog)
def sync_knowledge_on_save(sender, instance, **kwargs):
    if is_demo_mode() or not _knowledge_sync_enabled():
        return
    sync_instance(instance)

    if isinstance(instance, Customer):
        for vehicle in instance.vehicles.all():
            sync_instance(vehicle)
        for jobcard in instance.jobcards.all():
            sync_instance(jobcard)
        for invoice in Invoice.objects.filter(job_card__customer=instance).select_related('job_card__customer', 'job_card__vehicle').prefetch_related('lines'):
            sync_instance(invoice)
    elif isinstance(instance, Vehicle):
        for jobcard in instance.jobcards.all():
            sync_instance(jobcard)
        for invoice in Invoice.objects.filter(job_card__vehicle=instance).select_related('job_card__customer', 'job_card__vehicle').prefetch_related('lines'):
            sync_instance(invoice)
    elif isinstance(instance, JobCard):
        related_invoice = getattr(instance, 'invoice', None)
        if related_invoice:
            sync_instance(related_invoice)
    elif isinstance(instance, Service):
        for jobcard in instance.jobcards.all():
            sync_instance(jobcard)
        for line in InvoiceLine.objects.filter(service=instance).select_related('invoice__job_card__customer', 'invoice__job_card__vehicle'):
            sync_instance(line.invoice)
    elif isinstance(instance, Part):
        for movement in instance.movements.all():
            sync_instance(movement)
        for line in InvoiceLine.objects.filter(part=instance).select_related('invoice__job_card__customer', 'invoice__job_card__vehicle'):
            sync_instance(line.invoice)
    elif isinstance(instance, Invoice):
        for line in instance.lines.all():
            if line.service_id:
                sync_instance(line.service)
            if line.part_id:
                sync_instance(line.part)
    elif isinstance(instance, Estimate):
        if instance.job_card_id:
            sync_instance(instance.job_card)
    elif isinstance(instance, JobCardStatusLog):
        sync_instance(instance.job_card)
    elif isinstance(instance, InvoiceLine):
        sync_instance(instance.invoice)


@receiver(post_delete, sender=Customer)
@receiver(post_delete, sender=Vehicle)
@receiver(post_delete, sender=JobCard)
@receiver(post_delete, sender=Service)
@receiver(post_delete, sender=Part)
@receiver(post_delete, sender=Invoice)
@receiver(post_delete, sender=Estimate)
@receiver(post_delete, sender=InvoiceLine)
@receiver(post_delete, sender=StockMovement)
@receiver(post_delete, sender=JobCardStatusLog)
def sync_knowledge_on_delete(sender, instance, **kwargs):
    if is_demo_mode() or not _knowledge_sync_enabled():
        return
    delete_instance(instance)

    if isinstance(instance, InvoiceLine):
        sync_instance(instance.invoice)


@receiver(m2m_changed, sender=JobCard.services.through)
def sync_jobcard_service_change(sender, instance, action, **kwargs):
    if is_demo_mode() or not _knowledge_sync_enabled():
        return
    if action in {'post_add', 'post_remove', 'post_clear'}:
        sync_instance(instance)


User = apps.get_model('accounts', 'User')


@receiver(post_save, sender=User)
def sync_mechanic_user(sender, instance, **kwargs):
    if is_demo_mode() or not _knowledge_sync_enabled():
        return
    if getattr(instance, 'role', None) == 'mechanic':
        assigned_jobcards = instance.assigned_jobcards.all()
        sync_instance(instance)
        for jobcard in assigned_jobcards:
            sync_instance(jobcard)


@receiver(post_delete, sender=User)
def delete_mechanic_user(sender, instance, **kwargs):
    if is_demo_mode() or not _knowledge_sync_enabled():
        return
    delete_instance(instance)


@receiver(post_migrate)
def backfill_knowledge_after_migrate(sender, **kwargs):
    if sender.name == 'chatbot':
        rebuild_knowledge_base()