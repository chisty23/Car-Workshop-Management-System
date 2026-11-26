import logging
import os
from pathlib import Path
from django.conf import settings

from .demo import is_demo_mode

logger = logging.getLogger(__name__)

_firestore_client = None
_firebase_initialized = False


def get_firestore_client():
    """Returns the Firestore client, initializing Firebase Admin SDK if not already done."""
    global _firestore_client, _firebase_initialized

    if _firestore_client is not None:
        return _firestore_client

    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
    except ImportError:
        logger.warning("firebase_admin package not installed. Run: pip install firebase-admin")
        return None

    import json

    # 1. Try initializing via direct JSON string in environment variable (Ideal for Render / cloud)
    cred_json_str = getattr(settings, 'FIREBASE_CREDENTIALS_JSON', None) or os.getenv('FIREBASE_CREDENTIALS_JSON', '')
    if cred_json_str and cred_json_str.strip():
        try:
            if not firebase_admin._apps:
                cred_dict = json.loads(cred_json_str.strip())
                cred = credentials.Certificate(cred_dict)
                firebase_admin.initialize_app(cred)
                _firebase_initialized = True
                logger.info("Firebase Admin SDK initialized successfully from environment JSON credentials.")
            _firestore_client = firestore.client()
            return _firestore_client
        except Exception as e:
            logger.error(f"Failed to initialize Firebase Admin SDK from FIREBASE_CREDENTIALS_JSON: {e}")
            return None

    # 2. Try initializing via file path
    cred_path = getattr(settings, 'FIREBASE_CREDENTIALS_PATH', None)
    if cred_path:
        cred_path = Path(cred_path)
    
    if not cred_path or not cred_path.exists():
        # Auto-discover any firebase key file in BASE_DIR
        base_dir = Path(settings.BASE_DIR)
        candidates = list(base_dir.glob("*firebase*.json")) + [base_dir / "firebase_key.json"]
        found = next((p for p in candidates if p.exists()), None)
        if found:
            cred_path = found
        else:
            logger.debug(f"Firebase credentials not found. Firebase sync is paused.")
            return None

    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate(str(cred_path))
            firebase_admin.initialize_app(cred)
            _firebase_initialized = True
            logger.info(f"Firebase Admin SDK initialized successfully with credentials from {cred_path}.")

        _firestore_client = firestore.client()
        return _firestore_client
    except Exception as e:
        logger.error(f"Failed to initialize Firebase Admin SDK: {e}")
        return None


def _format_date(dt):
    if dt is None:
        return None
    try:
        return dt.isoformat()
    except Exception:
        return str(dt)


def _to_float(val):
    if val is None:
        return 0.0
    try:
        return float(val)
    except Exception:
        return 0.0


# ─── SERIALIZERS ─────────────────────────────────────────────────────────────

def serialize_customer(customer):
    return {
        'id': customer.pk,
        'full_name': customer.full_name,
        'phone_number': customer.phone_number,
        'email': customer.email or '',
        'address': customer.address or '',
        'portal_user_id': customer.portal_user_id,
        'created_at': _format_date(customer.created_at),
        'updated_at': _format_date(customer.updated_at),
    }


def serialize_vehicle(vehicle):
    return {
        'id': vehicle.pk,
        'registration_number': vehicle.registration_number,
        'brand': vehicle.brand,
        'model_name': vehicle.model_name,
        'manufacture_year': vehicle.manufacture_year,
        'customer_id': vehicle.customer_id,
        'customer_name': vehicle.customer.full_name if vehicle.customer else '',
        'engine_number': vehicle.engine_number or '',
        'chassis_number': vehicle.chassis_number or '',
        'color': vehicle.color or '',
        'fuel_type': vehicle.fuel_type,
        'notes': vehicle.notes or '',
        'created_at': _format_date(vehicle.created_at),
        'updated_at': _format_date(vehicle.updated_at),
    }


def serialize_jobcard(jobcard):
    services_list = []
    if jobcard.pk:
        services_list = [
            {'id': s.pk, 'code': s.code, 'name': s.name, 'price': _to_float(s.standard_price)}
            for s in jobcard.services.all()
        ]

    return {
        'id': jobcard.pk,
        'job_number': jobcard.job_number,
        'customer_id': jobcard.customer_id,
        'customer_name': jobcard.customer.full_name if jobcard.customer else '',
        'vehicle_id': jobcard.vehicle_id,
        'vehicle_reg': jobcard.vehicle.registration_number if jobcard.vehicle else '',
        'assigned_mechanic_id': jobcard.assigned_mechanic_id,
        'assigned_mechanic_name': jobcard.assigned_mechanic.username if jobcard.assigned_mechanic else '',
        'status': jobcard.status,
        'status_display': jobcard.get_status_display(),
        'bay_number': jobcard.bay_number,
        'bay_display': jobcard.get_bay_number_display(),
        'labor_hours': _to_float(jobcard.labor_hours),
        'complaint': jobcard.complaint or '',
        'diagnosis': jobcard.diagnosis or '',
        'work_notes': jobcard.work_notes or '',
        'estimated_cost': _to_float(jobcard.estimated_cost),
        'estimated_delivery': _format_date(jobcard.estimated_delivery),
        'services': services_list,
        'created_at': _format_date(jobcard.created_at),
        'updated_at': _format_date(jobcard.updated_at),
    }


def serialize_estimate(estimate):
    services_list = []
    if estimate.pk:
        services_list = [
            {'id': s.pk, 'code': s.code, 'name': s.name, 'price': _to_float(s.standard_price)}
            for s in estimate.services.all()
        ]

    return {
        'id': estimate.pk,
        'estimate_number': estimate.estimate_number,
        'customer_id': estimate.customer_id,
        'customer_name': estimate.customer.full_name if estimate.customer else '',
        'vehicle_id': estimate.vehicle_id,
        'vehicle_reg': estimate.vehicle.registration_number if estimate.vehicle else '',
        'job_card_id': estimate.job_card_id,
        'job_number': estimate.job_card.job_number if estimate.job_card else '',
        'parts_amount': _to_float(estimate.parts_amount),
        'labor_amount': _to_float(estimate.labor_amount),
        'discount_amount': _to_float(estimate.discount_amount),
        'tax_amount': _to_float(estimate.tax_amount),
        'subtotal': _to_float(estimate.subtotal),
        'total': _to_float(estimate.total),
        'status': estimate.status,
        'status_display': estimate.get_status_display(),
        'notes': estimate.notes or '',
        'validity_date': _format_date(estimate.validity_date),
        'services': services_list,
        'created_at': _format_date(estimate.created_at),
        'updated_at': _format_date(estimate.updated_at),
    }


def serialize_invoice(invoice):
    return {
        'id': invoice.pk,
        'invoice_number': invoice.invoice_number,
        'job_card_id': invoice.job_card_id,
        'job_number': invoice.job_card.job_number if invoice.job_card else '',
        'customer_name': invoice.job_card.customer.full_name if invoice.job_card and invoice.job_card.customer else '',
        'vehicle_reg': invoice.job_card.vehicle.registration_number if invoice.job_card and invoice.job_card.vehicle else '',
        'subtotal': _to_float(invoice.subtotal),
        'tax_amount': _to_float(invoice.tax_amount),
        'total_amount': _to_float(invoice.total_amount),
        'amount_paid': _to_float(invoice.amount_paid),
        'balance_due': _to_float(invoice.balance_due),
        'payment_method': invoice.payment_method,
        'payment_method_display': invoice.get_payment_method_display(),
        'payment_reference': invoice.payment_reference or '',
        'status': invoice.status,
        'status_display': invoice.get_status_display(),
        'notes': invoice.notes or '',
        'issued_at': _format_date(invoice.issued_at),
        'paid_at': _format_date(invoice.paid_at),
    }


def serialize_appointment(appointment):
    return {
        'id': appointment.pk,
        'appointment_number': appointment.appointment_number,
        'customer_id': appointment.customer_id,
        'customer_name': appointment.customer.full_name if appointment.customer else '',
        'vehicle_id': appointment.vehicle_id,
        'vehicle_reg': appointment.vehicle.registration_number if appointment.vehicle else '',
        'appointment_date': _format_date(appointment.appointment_date),
        'appointment_time': str(appointment.appointment_time) if appointment.appointment_time else '',
        'reason': appointment.reason or '',
        'assigned_mechanic_id': appointment.assigned_mechanic_id,
        'assigned_mechanic_name': appointment.assigned_mechanic.username if appointment.assigned_mechanic else '',
        'status': appointment.status,
        'status_display': appointment.get_status_display(),
        'notes': appointment.notes or '',
        'created_at': _format_date(appointment.created_at),
    }


def serialize_part(part):
    return {
        'id': part.pk,
        'part_number': part.part_number,
        'name': part.name,
        'description': part.description or '',
        'quantity_on_hand': part.quantity_on_hand,
        'reorder_level': part.reorder_level,
        'unit_cost': _to_float(part.unit_cost),
        'is_active': part.is_active,
        'created_at': _format_date(part.created_at),
        'updated_at': _format_date(part.updated_at),
    }


def serialize_service(service):
    return {
        'id': service.pk,
        'code': service.code,
        'name': service.name,
        'description': service.description or '',
        'standard_price': _to_float(service.standard_price),
        'is_active': service.is_active,
    }



# ─── GENERIC SYNC DISPATCHER ──────────────────────────────────────────────────

COLLECTION_MAP = {
    'Customer': ('customers', serialize_customer),
    'Vehicle': ('vehicles', serialize_vehicle),
    'JobCard': ('jobcards', serialize_jobcard),
    'Estimate': ('estimates', serialize_estimate),
    'Invoice': ('invoices', serialize_invoice),
    'Appointment': ('appointments', serialize_appointment),
    'Part': ('inventory', serialize_part),
    'Service': ('services', serialize_service),
}


def sync_document(instance, delete=False):
    """Syncs a single Django model instance to its corresponding Firestore collection."""
    if not getattr(settings, 'FIREBASE_AUTO_SYNC', True):
        return

    # Never write to Firestore from a sandboxed demo session.
    if is_demo_mode():
        return

    model_name = instance.__class__.__name__
    if model_name not in COLLECTION_MAP:
        return

    db = get_firestore_client()
    if db is None:
        return

    collection_name, serializer = COLLECTION_MAP[model_name]
    doc_id = str(instance.pk)

    try:
        doc_ref = db.collection(collection_name).document(doc_id)
        if delete:
            doc_ref.delete()
            logger.info(f"[Firebase Sync] Deleted {collection_name}/{doc_id}")
        else:
            data = serializer(instance)
            doc_ref.set(data, merge=True)
            logger.info(f"[Firebase Sync] Synced {collection_name}/{doc_id}")
    except Exception as e:
        logger.error(f"[Firebase Sync] Error syncing {collection_name}/{doc_id}: {e}")
