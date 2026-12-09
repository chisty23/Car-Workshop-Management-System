from __future__ import annotations

import json
import re
from typing import Any

from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Max, Min, Sum

from appointments.models import Appointment
from billing.models import Estimate, Invoice
from customers.models import Customer
from inventory.models import Part
from jobcards.models import JobCard
from services.models import Service
from vehicles.models import Vehicle


User = get_user_model()

# This is an explicit read-only allowlist. Never accept model names, fields,
# lookups, or relationship paths that are not listed here.
MODEL_ACCESS = {
    'jobcards': {
        'model': JobCard,
        'roles': {'admin', 'manager', 'receptionist', 'mechanic'},
        'fields': {
            'admin': {'job_number', 'status', 'bay_number', 'labor_hours', 'complaint', 'diagnosis', 'work_notes', 'estimated_cost', 'estimated_delivery', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'vehicle__brand', 'vehicle__model_name', 'assigned_mechanic__username', 'assigned_mechanic__first_name', 'assigned_mechanic__last_name'},
            'manager': {'job_number', 'status', 'bay_number', 'labor_hours', 'complaint', 'diagnosis', 'work_notes', 'estimated_cost', 'estimated_delivery', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'vehicle__brand', 'vehicle__model_name', 'assigned_mechanic__username', 'assigned_mechanic__first_name', 'assigned_mechanic__last_name'},
            'receptionist': {'job_number', 'status', 'bay_number', 'estimated_delivery', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'vehicle__brand', 'vehicle__model_name', 'assigned_mechanic__username'},
            'mechanic': {'job_number', 'status', 'bay_number', 'labor_hours', 'complaint', 'diagnosis', 'work_notes', 'estimated_delivery', 'created_at', 'updated_at', 'vehicle__registration_number', 'vehicle__brand', 'vehicle__model_name'},
        },
        'filter_fields': {'job_number', 'status', 'bay_number', 'estimated_delivery', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'vehicle__brand', 'vehicle__model_name', 'assigned_mechanic__username', 'assigned_mechanic__first_name', 'assigned_mechanic__last_name'},
        'aggregate_fields': {'id', 'labor_hours', 'estimated_cost'},
    },
    'customers': {
        'model': Customer,
        'roles': {'admin', 'manager', 'receptionist'},
        'fields': {'full_name', 'phone_number', 'email', 'created_at', 'updated_at'},
        'filter_fields': {'full_name', 'phone_number', 'email', 'created_at', 'updated_at'},
        'aggregate_fields': {'id'},
    },
    'vehicles': {
        'model': Vehicle,
        'roles': {'admin', 'manager', 'receptionist'},
        'fields': {'registration_number', 'brand', 'model_name', 'manufacture_year', 'fuel_type', 'color', 'created_at', 'updated_at', 'customer__full_name'},
        'filter_fields': {'registration_number', 'brand', 'model_name', 'manufacture_year', 'fuel_type', 'color', 'created_at', 'updated_at', 'customer__full_name'},
        'aggregate_fields': {'id', 'manufacture_year'},
    },
    'mechanics': {
        'model': User,
        'roles': {'admin', 'manager'},
        'fields': {'username', 'first_name', 'last_name', 'is_active', 'date_joined'},
        'filter_fields': {'username', 'first_name', 'last_name', 'is_active', 'date_joined'},
        'aggregate_fields': {'id'},
    },
    'inventory': {
        'model': Part,
        'roles': {'admin', 'manager', 'mechanic'},
        'fields': {
            'admin': {'part_number', 'name', 'description', 'quantity_on_hand', 'reorder_level', 'unit_cost', 'is_active', 'created_at', 'updated_at'},
            'manager': {'part_number', 'name', 'description', 'quantity_on_hand', 'reorder_level', 'unit_cost', 'is_active', 'created_at', 'updated_at'},
            'mechanic': {'part_number', 'name', 'description', 'quantity_on_hand', 'reorder_level', 'is_active', 'created_at', 'updated_at'},
        },
        'filter_fields': {'part_number', 'name', 'description', 'quantity_on_hand', 'reorder_level', 'is_active', 'created_at', 'updated_at'},
        'aggregate_fields': {'id', 'quantity_on_hand', 'reorder_level', 'unit_cost'},
    },
    'services': {
        'model': Service,
        'roles': {'admin', 'manager', 'receptionist', 'mechanic'},
        'fields': {
            'admin': {'code', 'name', 'description', 'standard_price', 'is_active', 'created_at', 'updated_at'},
            'manager': {'code', 'name', 'description', 'standard_price', 'is_active', 'created_at', 'updated_at'},
            'receptionist': {'code', 'name', 'description', 'is_active', 'created_at', 'updated_at'},
            'mechanic': {'code', 'name', 'description', 'is_active', 'created_at', 'updated_at'},
        },
        'filter_fields': {'code', 'name', 'description', 'is_active', 'created_at', 'updated_at'},
        'aggregate_fields': {'id', 'standard_price'},
    },
    'appointments': {
        'model': Appointment,
        'roles': {'admin', 'manager', 'receptionist', 'mechanic'},
        'fields': {
            'admin': {'appointment_number', 'appointment_date', 'appointment_time', 'reason', 'status', 'notes', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'assigned_mechanic__username'},
            'manager': {'appointment_number', 'appointment_date', 'appointment_time', 'reason', 'status', 'notes', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'assigned_mechanic__username'},
            'receptionist': {'appointment_number', 'appointment_date', 'appointment_time', 'reason', 'status', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'assigned_mechanic__username'},
            'mechanic': {'appointment_number', 'appointment_date', 'appointment_time', 'reason', 'status', 'created_at', 'vehicle__registration_number'},
        },
        'filter_fields': {'appointment_number', 'appointment_date', 'appointment_time', 'status', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number', 'assigned_mechanic__username'},
        'aggregate_fields': {'id'},
    },
    'invoices': {
        'model': Invoice,
        'roles': {'admin', 'manager'},
        'fields': {'invoice_number', 'subtotal', 'tax_amount', 'total_amount', 'amount_paid', 'status', 'issued_at', 'paid_at', 'payment_method', 'job_card__customer__full_name', 'job_card__vehicle__registration_number'},
        'filter_fields': {'invoice_number', 'status', 'issued_at', 'paid_at', 'payment_method', 'job_card__customer__full_name', 'job_card__vehicle__registration_number'},
        'aggregate_fields': {'id', 'subtotal', 'tax_amount', 'total_amount', 'amount_paid'},
    },
    'estimates': {
        'model': Estimate,
        'roles': {'admin', 'manager'},
        'fields': {'estimate_number', 'parts_amount', 'labor_amount', 'discount_amount', 'tax_amount', 'subtotal', 'total', 'status', 'validity_date', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number'},
        'filter_fields': {'estimate_number', 'status', 'validity_date', 'created_at', 'updated_at', 'customer__full_name', 'vehicle__registration_number'},
        'aggregate_fields': {'id', 'parts_amount', 'labor_amount', 'discount_amount', 'tax_amount', 'subtotal', 'total'},
    },
}

LOOKUPS = {'exact', 'iexact', 'icontains', 'contains', 'istartswith', 'iendswith', 'in', 'gte', 'gt', 'lte', 'lt', 'isnull'}
AGGREGATES = {'count': Count, 'sum': Sum, 'average': Avg, 'min': Min, 'max': Max}


def queryable_schema(role: str) -> dict[str, dict[str, list[str]]]:
    """Describe readable, filterable, and aggregatable fields allowed for this role."""
    schema = {}
    for alias, spec in MODEL_ACCESS.items():
        if role not in spec['roles']:
            continue
        fields = spec['fields'].get(role, spec['fields']) if isinstance(spec['fields'], dict) else spec['fields']
        aggregate_fields = set(spec['aggregate_fields'])
        if role not in {'admin', 'manager'}:
            aggregate_fields = {'id'}
            if role == 'mechanic' and alias == 'jobcards':
                aggregate_fields.add('labor_hours')
        schema[alias] = {
            'readable_fields': sorted(fields),
            'filterable_fields': sorted(spec['filter_fields'] & fields),
            'aggregate_fields': sorted(aggregate_fields),
        }
    return schema


def execute_read_queries(plan: dict[str, Any], role: str, user=None) -> str:
    """Execute up to four independently validated, bounded, read-only queries."""
    queries = plan.get('queries')
    if queries is None:
        queries = [plan]
    if not isinstance(queries, list) or not queries or len(queries) > 4:
        return json.dumps({'error': 'The requested database query set was invalid.'})

    results = []
    for index, query_plan in enumerate(queries, start=1):
        if not isinstance(query_plan, dict):
            results.append({'query': index, 'error': 'The requested database query was invalid.'})
            continue
        result = execute_read_query(query_plan, role, user)
        try:
            parsed = json.loads(result)
            if not isinstance(parsed, dict):
                parsed = {'result': parsed}
        except (TypeError, ValueError):
            parsed = {'error': result}
        results.append({'query': index, **parsed})

    return json.dumps({
        'query_results': results,
        'note': 'Each result is a live, read-only query against the current workshop database.',
    }, default=str, ensure_ascii=False)


def execute_read_query(plan: dict[str, Any], role: str, user=None) -> str:
    """Execute a strictly validated, bounded, read-only Django ORM query."""
    alias = plan.get('model')
    spec = MODEL_ACCESS.get(alias)
    if not spec or role not in spec['roles']:
        return 'The requested database area is not available to this role.'

    model = spec['model']
    allowed_fields = spec['fields'].get(role, spec['fields']) if isinstance(spec['fields'], dict) else spec['fields']
    allowed_filters = spec['filter_fields'] & allowed_fields
    queryset = model.objects.all()

    # Enforce row-level access independently of the AI-generated plan.
    if alias == 'mechanics':
        queryset = queryset.filter(role='mechanic')
    if role == 'mechanic' and alias == 'jobcards':
        queryset = queryset.filter(assigned_mechanic_id=getattr(user, 'pk', None))
    if role == 'mechanic' and alias == 'appointments':
        queryset = queryset.filter(assigned_mechanic_id=getattr(user, 'pk', None))
    if role == 'mechanic' and alias == 'vehicles':
        queryset = queryset.filter(jobcards__assigned_mechanic_id=getattr(user, 'pk', None)).distinct()

    filters = plan.get('filters', [])
    if not isinstance(filters, list) or len(filters) > 12:
        return 'The requested filters were invalid.'
    for item in filters:
        if not isinstance(item, dict):
            return 'A database filter was invalid.'
        field = item.get('field')
        lookup = item.get('lookup', 'exact')
        value = item.get('value')
        if field not in allowed_filters or lookup not in LOOKUPS:
            return 'The requested filter is outside the permitted database fields.'
        if isinstance(value, str) and len(value) > 160:
            return 'A requested filter value was too long.'
        if isinstance(value, list) and len(value) > 30:
            return 'A requested filter list was too large.'
        key = field if lookup == 'exact' else f'{field}__{lookup}'
        try:
            queryset = queryset.filter(**{key: value})
        except (TypeError, ValueError):
            return 'A database filter value could not be interpreted.'

    aggregates = plan.get('aggregates', [])
    if not isinstance(aggregates, list) or len(aggregates) > 4:
        return 'The requested calculations were invalid.'
    aggregate_expressions = {}
    for item in aggregates:
        if not isinstance(item, dict):
            return 'A database calculation was invalid.'
        function = item.get('function')
        field = item.get('field', 'id')
        output = item.get('alias', function)
        aggregate_fields = spec['aggregate_fields']
        if role not in {'admin', 'manager'}:
            aggregate_fields = {'id'}
            if role == 'mechanic' and alias == 'jobcards':
                aggregate_fields.add('labor_hours')
        if function not in AGGREGATES or field not in aggregate_fields:
            return 'The requested calculation is outside the permitted database fields.'
        if not isinstance(output, str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,24}', output):
            return 'A database calculation name was invalid.'
        if output in aggregate_expressions:
            return 'Duplicate database calculation names were requested.'
        aggregate_expressions[output] = AGGREGATES[function](field)

    group_by = plan.get('group_by', [])
    if not isinstance(group_by, list) or len(group_by) > 3 or any(field not in allowed_fields for field in group_by):
        return 'The requested grouping is outside the permitted database fields.'

    limit = plan.get('limit', 15)
    if not isinstance(limit, int) or isinstance(limit, bool):
        limit = 15
    limit = max(1, min(limit, 25))

    order_by = plan.get('order_by', [])
    if not isinstance(order_by, list) or len(order_by) > 3:
        return 'The requested sorting was invalid.'
    valid_order = []
    for field in order_by:
        clean_field = field[1:] if isinstance(field, str) and field.startswith('-') else field
        if clean_field not in allowed_fields and clean_field not in aggregate_expressions:
            return 'The requested sorting is outside the permitted fields.'
        valid_order.append(field)

    try:
        if aggregate_expressions and group_by:
            rows = list(queryset.values(*group_by).annotate(**aggregate_expressions).order_by(*(valid_order or group_by))[:limit])
            total = len(rows)
        elif aggregate_expressions:
            rows = [queryset.aggregate(**aggregate_expressions)]
            total = queryset.count()
        else:
            requested_fields = plan.get('fields', [])
            if not isinstance(requested_fields, list) or not requested_fields:
                requested_fields = sorted(allowed_fields)[:6]
            if len(requested_fields) > 10 or any(field not in allowed_fields for field in requested_fields):
                return 'The requested output fields are outside the permitted database fields.'
            total = queryset.count()
            query = queryset.values(*requested_fields)
            if valid_order:
                query = query.order_by(*valid_order)
            rows = list(query[:limit])
    except Exception:
        # Never return raw database errors, SQL, or schema details to the model/user.
        return 'The database could not complete that read query. Try narrowing the question.'

    payload = {
        'database': alias,
        'matching_records': total,
        'returned_rows': len(rows),
        'rows': rows,
        'note': 'Live read-only query against the current workshop database.',
    }
    return json.dumps(payload, default=str, ensure_ascii=False)
