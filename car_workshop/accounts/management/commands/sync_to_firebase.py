import sys
from django.core.management.base import BaseCommand
from django.conf import settings

from customers.models import Customer
from vehicles.models import Vehicle
from jobcards.models import JobCard
from billing.models import Estimate, Invoice
from appointments.models import Appointment
from inventory.models import Part
from services.models import Service

from car_workshop.firebase_sync import (
    get_firestore_client,
    serialize_customer,
    serialize_vehicle,
    serialize_jobcard,
    serialize_estimate,
    serialize_invoice,
    serialize_appointment,
    serialize_part,
    serialize_service,
)


class Command(BaseCommand):
    help = 'Bulk synchronizes all PostgreSQL records to Google Firebase Firestore collections'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Simulate the sync process and print serialized document stats without writing to Firestore',
        )
        parser.add_argument(
            '--collection',
            type=str,
            help='Sync only a specific collection (e.g. customers, vehicles, jobcards, estimates, invoices, appointments, inventory, services)',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        target_collection = options['collection']

        self.stdout.write(self.style.NOTICE("=== Car Workshop -> Firebase Firestore Sync ==="))

        db = None
        if not dry_run:
            db = get_firestore_client()
            if db is None:
                self.stderr.write(self.style.ERROR(
                    "Error: Could not connect to Firebase. Ensure firebase_admin is installed and your "
                    "service account JSON key is placed at 'firebase_key.json' (or configured in settings.py)."
                ))
                self.stderr.write(self.style.WARNING("Tip: Use '--dry-run' to inspect and validate the serialized data without live Firebase credentials."))
                sys.exit(1)

        tasks = [
            ('customers', Customer.objects.all(), serialize_customer),
            ('vehicles', Vehicle.objects.select_related('customer').all(), serialize_vehicle),
            ('jobcards', JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic').prefetch_related('services').all(), serialize_jobcard),
            ('estimates', Estimate.objects.select_related('customer', 'vehicle', 'job_card').prefetch_related('services').all(), serialize_estimate),
            ('invoices', Invoice.objects.select_related('job_card', 'job_card__customer', 'job_card__vehicle').all(), serialize_invoice),
            ('appointments', Appointment.objects.select_related('customer', 'vehicle', 'assigned_mechanic').all(), serialize_appointment),
            ('inventory', Part.objects.all(), serialize_part),
            ('services', Service.objects.all(), serialize_service),
        ]

        total_synced = 0
        total_errors = 0

        for col_name, queryset, serializer in tasks:
            if target_collection and target_collection.lower() != col_name.lower():
                continue

            count = queryset.count()
            self.stdout.write(f"\nProcessing '{col_name}' ({count} records)...")

            col_synced = 0
            col_errors = 0

            for obj in queryset:
                try:
                    data = serializer(obj)
                    doc_id = str(obj.pk)

                    if dry_run:
                        col_synced += 1
                    else:
                        db.collection(col_name).document(doc_id).set(data, merge=True)
                        col_synced += 1

                except Exception as e:
                    col_errors += 1
                    self.stderr.write(self.style.WARNING(f"  [ERROR] {col_name}/{obj.pk}: {e}"))

            total_synced += col_synced
            total_errors += col_errors

            status = f"Successfully {'[DRY RUN] simulated' if dry_run else 'synced'} {col_synced}/{count} documents to '{col_name}'."
            if col_errors > 0:
                status += f" ({col_errors} errors)"
            self.stdout.write(self.style.SUCCESS(f"  -> {status}"))

        self.stdout.write(self.style.NOTICE("\n================================================"))
        if dry_run:
            self.stdout.write(self.style.SUCCESS(f"DRY RUN COMPLETE: Verified {total_synced} total records across database."))
        else:
            self.stdout.write(self.style.SUCCESS(f"SYNC COMPLETE: {total_synced} records pushed to Firebase Firestore ({total_errors} errors)."))
