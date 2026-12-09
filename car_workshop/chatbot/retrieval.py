from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count, F, Q
from django.utils import timezone

from appointments.models import Appointment
from billing.models import Estimate, Invoice
from customers.models import Customer
from inventory.models import Part
from jobcards.models import JobCard
from services.models import Service
from vehicles.models import Vehicle

from .knowledge import build_knowledge_context
from reports.insights import build_analytics_context, build_reminders_brief


User = get_user_model()


@dataclass
class RetrievalResult:
    intent: str
    context_text: str
    source_count: int = 0


REPAIR_STATUS_MAP = {
    'pending': [JobCard.STATUS_PENDING],
    'waiting': [JobCard.STATUS_PENDING, JobCard.STATUS_WAITING_PARTS],
    'waiting_parts': [JobCard.STATUS_WAITING_PARTS],
    'under_repair': [JobCard.STATUS_IN_PROGRESS, JobCard.STATUS_WAITING_PARTS],
    'active': [JobCard.STATUS_PENDING, JobCard.STATUS_IN_PROGRESS, JobCard.STATUS_WAITING_PARTS],
    'completed': [JobCard.STATUS_COMPLETED, JobCard.STATUS_DELIVERED],
}


def _contains_keyword(text: str, keyword: str) -> bool:
    """Match whole words/phrases so short terms like 'ev' don't match inside 'ever'."""
    pattern = r'(?<!\w)' + re.escape(keyword.lower()) + r'(?!\w)'
    return re.search(pattern, text) is not None


def _contains_any_keyword(text: str, keywords: list[str]) -> bool:
    return any(_contains_keyword(text, keyword) for keyword in keywords)


def detect_intents(question: str) -> list[str]:
    text = question.lower()
    intents = []

    if _contains_any_keyword(
        text,
        [
            'inventory',
            'inventories',
            'stock',
            'part',
            'parts',
            'spare',
            'supplies',
            'reorder',
            'restock',
            'low stock',
            'need to add',
            'need add',
            'add to inventory',
            'should add',
            'brake',
            'tire',
            'tyre',
            'oil',
            'battery',
            'filter', 'filters', 'coolant', 'spark plug', 'alternator', 'radiator',
            'clutch', 'wiper', 'headlight', 'fuel pump', 'cabin', 'air conditioning',
            'engine component', 'spare component', 'brake fluid', 'transmission fluid',
        ]
    ):
        intents.append('inventory')
    if _contains_any_keyword(text, ['repair', 'repair history', 'job card', 'jobcard', 'car', 'vehicle', 'waiting', 'under repair', 'service history', 'symptom', 'diagnose', 'diagnosis', 'noise', 'vibration', 'leak', 'overheat', 'wont start', 'won’t start', 'warning light', 'check engine', 'misfire', 'breakdown']):
        intents.append('repairs')
    if _contains_any_keyword(text, ['summarize jc', 'summary of jc', 'job card summary', 'jc-']):
        intents.append('jobcard_summary')
    if _contains_any_keyword(text, ['due for service', 'maintenance reminder', 'maintenance due']):
        intents.append('maintenance')
    if _contains_any_keyword(text, ["today's workshop summary", 'daily workshop summary', 'workshop summary today']):
        intents.append('daily_summary')
    if _contains_any_keyword(text, ['estimate', 'quotation', 'quote']):
        intents.append('estimates')
    if _contains_any_keyword(text, ['customer', 'customers', 'owner', 'owners']):
        intents.append('customers')
    if _contains_any_keyword(text, ['mechanic', 'mechanics', 'technician', 'technicians', 'staff', 'workforce', 'team members', 'assigned']):
        intents.append('mechanics')
    if _contains_any_keyword(text, ['invoice', 'bill', 'payment', 'paid', 'amount', 'total']):
        intents.append('billing')
    if _contains_any_keyword(text, ['service', 'services', 'maintenance']):
        intents.append('services')
    if _contains_any_keyword(text, ['revenue', 'sale', 'sales', 'profit', 'turnover', 'trend', 'analytics', 'dashboard', 'performance', 'growth', 'productivity', 'stat', 'statistics', 'busiest', 'popular']):
        intents.append('analytics')
    if _contains_any_keyword(text, ['news', 'headline', 'recall', 'bulletin', 'tsb', 'technical service bulletin', 'ev', 'electric vehicle', 'maintenance tip']):
        intents.append('news')

    if not intents:
        intents.append('general')

    return list(dict.fromkeys(intents))


def extract_customer_name(question: str) -> str | None:
    possessive = re.search(r"([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)'s\b", question)
    if possessive:
        return possessive.group(1).strip()

    lowered = question.lower()
    for marker in ['for ', 'about ', 'of ']:
        if marker in lowered:
            tail = lowered.split(marker, 1)[1]
            tokens = re.split(r'[^A-Za-z]+', tail)
            tokens = [token for token in tokens if token]
            if tokens:
                return ' '.join(token.capitalize() for token in tokens[:3])

    return None


def extract_inventory_term(question: str) -> str | None:
    text = question.lower()
    match = re.search(r'how many\s+(.+?)\s+(?:are|is|do|does|available|in stock|left|exist)', text)
    if match:
        term = match.group(1).strip()
        term = term.replace('currently', '').replace('available', '').strip()
        if term:
            return term

    for term in ['brake pads', 'brake pad', 'tires', 'tyres', 'tire', 'tyre', 'oil filter', 'battery', 'engine oil']:
        if term in text:
            return term

    return None


def extract_job_number(question: str) -> str | None:
    match = re.search(r'(JC-[0-9]{8}-[A-Z0-9]{6})', question.upper())
    return match.group(1) if match else None


def extract_estimate_number(question: str) -> str | None:
    match = re.search(r'(EST-[0-9]{8}-[A-Z0-9]{6})', question.upper())
    return match.group(1) if match else None


def extract_registration(question: str) -> str | None:
    match = re.search(r'([A-Z]{2,5}[\-\s]?[0-9]{2,6})', question.upper())
    return match.group(1).replace(' ', '-') if match else None


def _format_vehicle(vehicle: Vehicle) -> str:
    return f'{vehicle.registration_number} - {vehicle.brand} {vehicle.model_name} (Owner: {vehicle.customer.full_name})'


def _format_jobcard(jobcard: JobCard) -> str:
    mechanic = jobcard.assigned_mechanic.get_full_name() if jobcard.assigned_mechanic else 'Unassigned'
    return (
        f'{jobcard.job_number}: {jobcard.vehicle.registration_number} '
        f'({jobcard.vehicle.brand} {jobcard.vehicle.model_name}) '
        f'- Status: {jobcard.get_status_display()} - Mechanic: {mechanic}'
    )


def _build_repair_context(question: str, role: str = 'admin', user=None) -> tuple[str, int]:
    text = question.lower()
    statuses = None
    for keyword, value in REPAIR_STATUS_MAP.items():
        if keyword.replace('_', ' ') in text:
            statuses = value
            break

    query = JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic').prefetch_related('services')

    if role == 'mechanic':
        query = query.filter(assigned_mechanic=user) if user is not None else query.none()

    customer_name = extract_customer_name(question)
    if customer_name:
        customers = Customer.objects.filter(full_name__icontains=customer_name)
        if customers.exists():
            query = query.filter(customer__in=customers)

    if 'waiting' in text and statuses is None:
        statuses = REPAIR_STATUS_MAP['waiting']
    elif any(keyword in text for keyword in ['under repair', 'currently under repair', 'repairing', 'in progress']) and statuses is None:
        statuses = REPAIR_STATUS_MAP['under_repair']

    if statuses:
        query = query.filter(status__in=statuses)

    if 'history' in text:
        query = query.order_by('-created_at')
    else:
        query = query.order_by('-created_at')[:10]

    jobcards = list(query)
    if not jobcards:
        return 'No matching repair records were found in the database.', 0

    lines = ['Relevant repair records:']
    for jobcard in jobcards:
        service_names = ', '.join(service.name for service in jobcard.services.all()) or 'No services linked'
        lines.append(f'- {_format_jobcard(jobcard)} | Services: {service_names}')

    return '\n'.join(lines), len(jobcards)


def _build_inventory_context(question: str, role: str = 'admin') -> tuple[str, int]:
    text = question.lower()
    term = extract_inventory_term(question)
    query = Part.objects.filter(is_active=True)

    wants_restock = any(
        keyword in text
        for keyword in ['add', 'reorder', 'restock', 'low stock', 'shortage', 'need', 'needs', 'should add']
    )

    if wants_restock:
        query = query.filter(quantity_on_hand__lte=F('reorder_level'))

    if term:
        normalized = term.replace('tyres', 'tire').replace('tyre', 'tire')
        query = query.filter(Q(name__icontains=normalized) | Q(description__icontains=normalized))

    parts = list(query.order_by('name')[:20])
    if not parts:
        if wants_restock:
            return 'No parts are currently below their reorder level. Inventory appears healthy.', 0
        return 'No matching inventory parts were found.', 0

    total_quantity = sum(part.quantity_on_hand for part in parts)
    if term and len(parts) == 1:
        return f'There are currently {parts[0].quantity_on_hand} {parts[0].name} available.', 1

    if wants_restock:
        lines = ['These parts should be restocked soon because their stock is at or below reorder level:']
    else:
        lines = ['Relevant inventory records:']

    for part in parts:
        gap = max(part.reorder_level - part.quantity_on_hand, 0)
        restock_note = f' | Restock gap: {gap}' if wants_restock else ''
        cost_note = f', unit cost {part.unit_cost}' if role in {'admin', 'manager'} else ''
        lines.append(
            f'- {part.part_number} - {part.name}: {part.quantity_on_hand} in stock, reorder level {part.reorder_level}{cost_note}{restock_note}'
        )

    if wants_restock:
        lines.append('These are the inventory items to review for replenishment.')
    else:
        lines.append(f'Total quantity across matching parts: {total_quantity}')

    return '\n'.join(lines), len(parts)


def _build_customer_vehicle_context(question: str) -> tuple[str, int]:
    """Return customer directory records and their linked vehicles."""
    customer_name = extract_customer_name(question)
    customers_query = Customer.objects.all()
    vehicles_query = Vehicle.objects.select_related('customer')

    if customer_name:
        customers_query = customers_query.filter(full_name__icontains=customer_name)
        vehicles_query = vehicles_query.filter(customer__full_name__icontains=customer_name)

    customers = list(customers_query.order_by('full_name')[:20])
    vehicles = list(vehicles_query.order_by('registration_number')[:20])
    if not customers and not vehicles:
        return 'No matching customer or vehicle records were found.', 0

    lines = ['Customer records:']
    for customer in customers:
        contact = f' | Phone: {customer.phone_number}' if customer.phone_number else ''
        email = f' | Email: {customer.email}' if customer.email else ''
        lines.append(f'- {customer.full_name}{contact}{email}')

    if vehicles:
        lines.append('Linked vehicle records:')
        for vehicle in vehicles:
            lines.append(f'- {_format_vehicle(vehicle)}')

    return '\n'.join(lines), len(customers) + len(vehicles)


def _build_customer_history_context(question: str, role: str = 'admin', user=None) -> tuple[str, int]:
    customer_name = extract_customer_name(question)
    query = JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic').prefetch_related('services', 'status_logs')

    if role == 'mechanic':
        query = query.filter(assigned_mechanic=user) if user is not None else query.none()
    if customer_name:
        query = query.filter(customer__full_name__icontains=customer_name)

    jobcards = list(query.order_by('-created_at')[:15])
    if not jobcards:
        return 'No repair history was found for the requested customer or vehicle.', 0

    lines = ['Repair history:']
    grouped: dict[int, list[JobCard]] = {}
    for jobcard in jobcards:
        grouped.setdefault(jobcard.vehicle_id, []).append(jobcard)

    for vehicle_jobcards in grouped.values():
        vehicle = vehicle_jobcards[0].vehicle
        lines.append(f'{vehicle.registration_number} - {vehicle.brand} {vehicle.model_name}:')
        for jobcard in vehicle_jobcards:
            lines.append(f'  - {jobcard.job_number} | {jobcard.get_status_display()} | {jobcard.created_at:%Y-%m-%d} | {jobcard.complaint}')

    return '\n'.join(lines), len(jobcards)


def _build_jobcard_summary_context(question: str, role: str = 'admin', user=None) -> tuple[str, int]:
    job_number = extract_job_number(question)
    query = JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic').prefetch_related('services')
    if role == 'mechanic':
        query = query.filter(assigned_mechanic=user) if user is not None else query.none()
    if job_number:
        query = query.filter(job_number=job_number)
    else:
        query = query.order_by('-created_at')[:1]

    jobcards = list(query)
    if not jobcards:
        return 'No matching job card was found for summary.', 0

    lines = ['Job card summary:']
    for jobcard in jobcards:
        lines.append(f'- Job Card: {jobcard.job_number}')
        lines.append(f'  Customer: {jobcard.customer.full_name}')
        lines.append(f'  Vehicle: {jobcard.vehicle.registration_number} ({jobcard.vehicle.brand} {jobcard.vehicle.model_name})')
        if role != 'receptionist':
            lines.append(f'  Complaint: {jobcard.complaint}')
            lines.append(f'  Diagnosis: {jobcard.diagnosis or "N/A"}')
        lines.append(f'  Services: {", ".join(service.name for service in jobcard.services.all()) or "None"}')
        if role != 'receptionist':
            lines.append(f'  Mechanic: {jobcard.assigned_mechanic.get_full_name() if jobcard.assigned_mechanic else "Unassigned"}')
        lines.append(f'  Status: {jobcard.get_status_display()}')
        if role != 'receptionist':
            lines.append(f'  Notes: {jobcard.work_notes or "N/A"}')

    return '\n'.join(lines), len(jobcards)


def _build_maintenance_due_context() -> tuple[str, int]:
    threshold_date = timezone.localdate() - timedelta(days=180)
    jobs = (
        JobCard.objects.select_related('vehicle', 'customer')
        .filter(status__in=[JobCard.STATUS_COMPLETED, JobCard.STATUS_DELIVERED], created_at__date__lte=threshold_date)
        .order_by('created_at')[:20]
    )

    if not jobs:
        return 'No vehicles currently match the available due-service heuristic from workshop records.', 0

    lines = ['Vehicles potentially due for service based on completed/delivered jobs older than 180 days:']
    for item in jobs:
        lines.append(f'- {item.vehicle.registration_number} ({item.customer.full_name}) | Last completed record: {item.created_at:%Y-%m-%d}')
    return '\n'.join(lines), len(jobs)


def _build_daily_summary_context() -> tuple[str, int]:
    today = timezone.localdate()
    appointments = Appointment.objects.filter(appointment_date=today)
    active_jobs = JobCard.objects.filter(status__in=[JobCard.STATUS_PENDING, JobCard.STATUS_IN_PROGRESS, JobCard.STATUS_WAITING_PARTS])
    completed_today = JobCard.objects.filter(status=JobCard.STATUS_COMPLETED, updated_at__date=today)
    waiting_parts = JobCard.objects.filter(status=JobCard.STATUS_WAITING_PARTS)
    low_stock = Part.objects.filter(is_active=True, quantity_on_hand__lte=F('reorder_level'))

    lines = [
        f"Today's workshop summary ({today}):",
        f'- Appointments: total={appointments.count()}, checked-in={appointments.filter(status=Appointment.STATUS_CHECKED_IN).count()}, completed={appointments.filter(status=Appointment.STATUS_COMPLETED).count()}',
        f'- Active jobs: {active_jobs.count()}',
        f'- Completed jobs today: {completed_today.count()}',
        f'- Waiting-parts jobs: {waiting_parts.count()}',
        f'- Low-stock alerts: {low_stock.count()}',
    ]
    return '\n'.join(lines), 1


def _build_estimate_context(question: str) -> tuple[str, int]:
    estimate_number = extract_estimate_number(question)
    query = Estimate.objects.select_related('customer', 'vehicle', 'job_card').prefetch_related('services')
    if estimate_number:
        query = query.filter(estimate_number=estimate_number)
    estimates = list(query.order_by('-created_at')[:10])
    if not estimates:
        return 'No matching estimates were found.', 0

    lines = ['Estimate details:']
    for estimate in estimates:
        services = ', '.join(service.name for service in estimate.services.all()) or 'None'
        lines.append(
            f'- {estimate.estimate_number} | {estimate.customer.full_name} | {estimate.vehicle.registration_number} | '
            f'Status: {estimate.get_status_display()} | Services: {services} | Parts: {estimate.parts_amount} | '
            f'Labor: {estimate.labor_amount} | Discount: {estimate.discount_amount} | Tax: {estimate.tax_amount} | Total: {estimate.total}'
        )
    return '\n'.join(lines), len(estimates)


def _build_mechanic_context() -> tuple[str, int]:
    mechanic_queryset = User.objects.filter(role='mechanic')
    total_mechanics = mechanic_queryset.count()
    active_mechanics = mechanic_queryset.filter(is_active=True).count()

    if not total_mechanics:
        return 'No mechanics were found in the staff records. Total mechanics: 0.', 0

    mechanics = list(
        mechanic_queryset.annotate(assigned_jobs=Count('assigned_jobcards'))
        .order_by('-assigned_jobs', 'username')[:15]
    )
    lines = [
        'Mechanic workforce summary:',
        f'- Total mechanics: {total_mechanics}',
        f'- Active mechanics: {active_mechanics}',
        f'- Inactive mechanic accounts: {total_mechanics - active_mechanics}',
        'Mechanics and assigned work (up to 15 accounts):',
    ]
    for mechanic in mechanics:
        lines.append(f'- {mechanic.get_full_name() or mechanic.username}: {mechanic.assigned_jobs} assigned job cards')
    return '\n'.join(lines), total_mechanics


def _build_billing_context(question: str) -> tuple[str, int]:
    customer_name = extract_customer_name(question)
    query = Invoice.objects.select_related('job_card__customer', 'job_card__vehicle')

    if customer_name:
        query = query.filter(job_card__customer__full_name__icontains=customer_name)

    invoices = list(query.order_by('-issued_at')[:10])
    if not invoices:
        return 'No matching invoices were found.', 0

    lines = ['Relevant invoices:']
    for invoice in invoices:
        lines.append(
            f'- {invoice.invoice_number} | {invoice.job_card.customer.full_name} | {invoice.job_card.vehicle.registration_number} | '
            f'Status: {invoice.get_status_display()} | Total: {invoice.total_amount}'
        )
    return '\n'.join(lines), len(invoices)


def _build_service_context(role: str = 'admin') -> tuple[str, int]:
    services = list(Service.objects.filter(is_active=True).order_by('name')[:20])
    if not services:
        return 'No active services were found.', 0

    lines = ['Active services:']
    for service in services:
        price_note = f': standard price {service.standard_price}' if role in {'admin', 'manager'} else ''
        lines.append(f'- {service.code} - {service.name}{price_note}')
    return '\n'.join(lines), len(services)


def _build_analytics_context(role: str) -> tuple[str, int]:
    if role not in {'admin', 'manager'}:
        return 'Financial analytics are restricted for this role.', 0
    return build_analytics_context(role), 1


def _build_news_context() -> tuple[str, int]:
    brief = build_reminders_brief()
    return brief, 1 if brief else 0


def build_retrieval_context(question: str, role: str = 'admin', user=None) -> RetrievalResult:
    intents = detect_intents(question)
    blocks: list[str] = []
    source_count = 0

    # Keep indexed retrieval inside the signed-in role's data scope.
    role_document_scope = {
        'admin': {'customer', 'vehicle', 'jobcard', 'service', 'part', 'invoice', 'estimate', 'stock_movement', 'jobcard_status_log'},
        'manager': {'customer', 'vehicle', 'jobcard', 'service', 'part', 'invoice', 'estimate', 'stock_movement', 'jobcard_status_log'},
        'receptionist': {'customer', 'vehicle'},
        'mechanic': set(),
    }
    allowed_kinds = role_document_scope.get(role, set())
    knowledge_context = build_knowledge_context(question, allowed_kinds=allowed_kinds) if intents != ['general'] else ''
    if knowledge_context:
        blocks.append(knowledge_context)

    if 'repairs' in intents:
        repair_context, count = _build_repair_context(question, role, user)
        blocks.append(repair_context)
        source_count += count
        if 'history' in question.lower() or extract_customer_name(question):
            history_context, history_count = _build_customer_history_context(question, role, user)
            if history_count:
                blocks.append(history_context)
                source_count += history_count

    if 'inventory' in intents:
        if role in {'admin', 'manager', 'mechanic'}:
            inventory_context, count = _build_inventory_context(question, role)
            blocks.append(inventory_context)
            source_count += count
        else:
            blocks.append('Inventory records are restricted for this role.')

    if 'customers' in intents:
        if role == 'mechanic':
            blocks.append('Customer directory access is restricted for this role.')
        else:
            customer_context, count = _build_customer_vehicle_context(question)
            blocks.append(customer_context)
            source_count += count

    if 'mechanics' in intents:
        if role in {'admin', 'manager'}:
            mechanic_context, count = _build_mechanic_context()
            blocks.append(mechanic_context)
            source_count += count
        else:
            blocks.append('Staff workload details are restricted for this role.')

    if 'billing' in intents:
        if role in {'admin', 'manager'}:
            billing_context, count = _build_billing_context(question)
            blocks.append(billing_context)
            source_count += count
        else:
            blocks.append('Billing data is restricted for this role.')

    if 'services' in intents:
        service_context, count = _build_service_context(role)
        blocks.append(service_context)
        source_count += count

    if 'analytics' in intents:
        analytics_context, count = _build_analytics_context(role)
        blocks.append(analytics_context)
        source_count += count

    if 'jobcard_summary' in intents:
        summary_context, count = _build_jobcard_summary_context(question, role, user)
        blocks.append(summary_context)
        source_count += count

    if 'maintenance' in intents:
        if role in {'admin', 'manager', 'receptionist'}:
            maintenance_context, count = _build_maintenance_due_context()
            blocks.append(maintenance_context)
            source_count += count
        else:
            blocks.append('Maintenance reminder directory access is restricted for this role.')

    if 'daily_summary' in intents:
        if role in {'admin', 'manager'}:
            daily_context, count = _build_daily_summary_context()
            blocks.append(daily_context)
            source_count += count
        else:
            blocks.append('Workshop-wide operational summaries are restricted for this role.')

    if 'estimates' in intents:
        if role in {'admin', 'manager'}:
            estimate_context, count = _build_estimate_context(question)
            blocks.append(estimate_context)
            source_count += count
        else:
            blocks.append('Estimate and pricing breakdowns are restricted for this role.')

    if 'news' in intents:
        news_context, count = _build_news_context()
        blocks.append(news_context)
        source_count += count

    if role == 'mechanic':
        blocks.append('Mechanic access note: financial analytics and billing details are intentionally hidden from this role.')

    if role == 'receptionist':
        blocks.append('Receptionist access note: general service and customer operations are available; financial reporting is limited.')

    if not blocks:
        blocks.append('No directly relevant records were identified. Try asking about customers, vehicles, job cards, inventory parts, invoices, or mechanics.')

    return RetrievalResult(intent=', '.join(intents), context_text='\n\n'.join(blocks), source_count=source_count)
