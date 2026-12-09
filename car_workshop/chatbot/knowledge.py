from __future__ import annotations

import hashlib
import json
import math
import os
import re
from dataclasses import dataclass
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.apps import apps
from django.db import transaction

from billing.models import Estimate, Invoice, InvoiceLine
from customers.models import Customer
from inventory.models import Part, StockMovement
from jobcards.models import JobCard, JobCardStatusLog
from services.models import Service
from vehicles.models import Vehicle

from .models import KnowledgeDocument


OPENROUTER_EMBEDDINGS_URL = 'https://openrouter.ai/api/v1/embeddings'
OPENAI_EMBEDDINGS_URL = 'https://api.openai.com/v1/embeddings'


@dataclass
class KnowledgeEntry:
    title: str
    content: str
    metadata: dict


def _normalize_text(text: str) -> str:
    return re.sub(r'\s+', ' ', text).strip()


def _content_hash(content: str) -> str:
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def _tokenize(text: str) -> list[str]:
    return [token for token in re.split(r'[^a-z0-9]+', text.lower()) if token]


def _local_embedding(text: str, dimensions: int = 64) -> list[float]:
    vector = [0.0] * dimensions
    for token in _tokenize(text):
        digest = hashlib.sha256(token.encode('utf-8')).digest()
        index = digest[0] % dimensions
        weight = 1.0 + (digest[1] / 255.0)
        vector[index] += weight

    norm = math.sqrt(sum(value * value for value in vector))
    if norm:
        vector = [value / norm for value in vector]
    return vector


def _remote_embedding(text: str) -> list[float] | None:
    openai_key = os.getenv('OPENAI_API_KEY')
    if openai_key:
        payload = {
            'model': os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small'),
            'input': text,
        }
        request = Request(
            OPENAI_EMBEDDINGS_URL,
            data=json.dumps(payload).encode('utf-8'),
            headers={
                'Authorization': f'Bearer {openai_key}',
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            },
            method='POST',
        )

        try:
            with urlopen(request, timeout=45) as response:
                data = json.loads(response.read().decode('utf-8'))
        except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError):
            return None

        embedding_data = data.get('data') or []
        if not embedding_data:
            return None

        vector = embedding_data[0].get('embedding')
        if isinstance(vector, list) and vector:
            return [float(value) for value in vector]

        return None

    api_key = os.getenv('OPENROUTER_API_KEY')
    model = os.getenv('OPENROUTER_EMBEDDING_MODEL', 'openai/text-embedding-3-small')
    if not api_key:
        return None

    payload = {
        'model': model,
        'input': text,
    }

    request = Request(
        OPENROUTER_EMBEDDINGS_URL,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'HTTP-Referer': os.getenv('OPENROUTER_APP_URL', 'http://localhost:8000'),
            'X-Title': os.getenv('OPENROUTER_APP_NAME', 'Car Workshop Management System'),
        },
        method='POST',
    )

    try:
        with urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode('utf-8'))
    except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None

    embedding_data = data.get('data') or []
    if not embedding_data:
        return None

    vector = embedding_data[0].get('embedding')
    if isinstance(vector, list) and vector:
        return [float(value) for value in vector]

    return None


def generate_embedding(text: str) -> list[float]:
    normalized = _normalize_text(text)
    remote = _remote_embedding(normalized)
    return remote if remote is not None else _local_embedding(normalized)


def _model_label(instance) -> str:
    return f'{instance._meta.app_label}.{instance.__class__.__name__}'


def _upsert_knowledge(instance, entry: KnowledgeEntry) -> KnowledgeDocument:
    content = _normalize_text(entry.content)
    embedding = generate_embedding(f'{entry.title}\n{content}')
    defaults = {
        'title': entry.title,
        'content': content,
        'metadata': entry.metadata,
        'embedding': embedding,
        'content_hash': _content_hash(content),
    }
    document, _ = KnowledgeDocument.objects.update_or_create(
        source_app=instance._meta.app_label,
        source_model=instance.__class__.__name__,
        source_object_id=str(instance.pk),
        defaults=defaults,
    )
    return document


def delete_knowledge(instance) -> None:
    KnowledgeDocument.objects.filter(
        source_app=instance._meta.app_label,
        source_model=instance.__class__.__name__,
        source_object_id=str(instance.pk),
    ).delete()


def _customer_entry(customer: Customer) -> KnowledgeEntry:
    vehicle_summaries = [
        f'{vehicle.registration_number} - {vehicle.brand} {vehicle.model_name} ({vehicle.fuel_type})'
        for vehicle in customer.vehicles.select_related('customer').all()
    ]
    jobcards = customer.jobcards.select_related('vehicle', 'assigned_mechanic').all()
    invoice_count = Invoice.objects.filter(job_card__customer=customer).count()
    content = '\n'.join(
        [
            f'Customer: {customer.full_name}',
            f'Phone: {customer.phone_number}',
            f'Email: {customer.email or "N/A"}',
            f'Address: {customer.address or "N/A"}',
            f'Vehicles: {"; ".join(vehicle_summaries) if vehicle_summaries else "None"}',
            f'Open job cards: {jobcards.count()}',
            f'Total invoices: {invoice_count}',
        ]
    )
    return KnowledgeEntry(title=customer.full_name, content=content, metadata={'kind': 'customer', 'phone_number': customer.phone_number})


def _vehicle_entry(vehicle: Vehicle) -> KnowledgeEntry:
    jobcards = vehicle.jobcards.select_related('customer', 'assigned_mechanic').prefetch_related('services').all()
    content = '\n'.join(
        [
            f'Vehicle: {vehicle.registration_number}',
            f'Owner: {vehicle.customer.full_name}',
            f'Brand: {vehicle.brand}',
            f'Model: {vehicle.model_name}',
            f'Year: {vehicle.manufacture_year or "N/A"}',
            f'Fuel: {vehicle.get_fuel_type_display()}',
            f'Notes: {vehicle.notes or "N/A"}',
            'Repair history:',
        ]
        + [
            f'- {jobcard.job_number} | {jobcard.get_status_display()} | {jobcard.created_at:%Y-%m-%d} | {jobcard.complaint}'
            for jobcard in jobcards
        ]
    )
    return KnowledgeEntry(title=vehicle.registration_number, content=content, metadata={'kind': 'vehicle', 'customer_id': vehicle.customer_id})


def _jobcard_entry(jobcard: JobCard) -> KnowledgeEntry:
    services = ', '.join(service.name for service in jobcard.services.all()) or 'None'
    content = '\n'.join(
        [
            f'Job Card: {jobcard.job_number}',
            f'Customer: {jobcard.customer.full_name}',
            f'Vehicle: {jobcard.vehicle.registration_number} - {jobcard.vehicle.brand} {jobcard.vehicle.model_name}',
            f'Status: {jobcard.get_status_display()}',
            f'Mechanic: {jobcard.assigned_mechanic.get_full_name() if jobcard.assigned_mechanic else "Unassigned"}',
            f'Complaint: {jobcard.complaint}',
            f'Diagnosis: {jobcard.diagnosis or "N/A"}',
            f'Work Notes: {jobcard.work_notes or "N/A"}',
            f'Estimated Cost: {jobcard.estimated_cost}',
            f'Estimated Delivery: {jobcard.estimated_delivery or "N/A"}',
            f'Services: {services}',
        ]
    )
    return KnowledgeEntry(title=jobcard.job_number, content=content, metadata={'kind': 'jobcard', 'status': jobcard.status})


def _service_entry(service: Service) -> KnowledgeEntry:
    content = '\n'.join(
        [
            f'Service: {service.code} - {service.name}',
            f'Description: {service.description or "N/A"}',
            f'Standard Price: {service.standard_price}',
            f'Active: {service.is_active}',
        ]
    )
    return KnowledgeEntry(title=service.name, content=content, metadata={'kind': 'service', 'code': service.code})


def _part_entry(part: Part) -> KnowledgeEntry:
    content = '\n'.join(
        [
            f'Part: {part.part_number} - {part.name}',
            f'Description: {part.description or "N/A"}',
            f'Quantity on Hand: {part.quantity_on_hand}',
            f'Reorder Level: {part.reorder_level}',
            f'Unit Cost: {part.unit_cost}',
            f'Active: {part.is_active}',
        ]
    )
    return KnowledgeEntry(title=part.name, content=content, metadata={'kind': 'part', 'part_number': part.part_number})


def _invoice_entry(invoice: Invoice) -> KnowledgeEntry:
    line_summaries = [
        f'- {line.description} | {line.quantity} x {line.unit_price} = {line.line_total}'
        for line in invoice.lines.all()
    ]
    content = '\n'.join(
        [
            f'Invoice: {invoice.invoice_number}',
            f'Customer: {invoice.job_card.customer.full_name}',
            f'Vehicle: {invoice.job_card.vehicle.registration_number}',
            f'Status: {invoice.get_status_display()}',
            f'Subtotal: {invoice.subtotal}',
            f'Tax: {invoice.tax_amount}',
            f'Total: {invoice.total_amount}',
            f'Notes: {invoice.notes or "N/A"}',
            'Lines:',
            *line_summaries,
        ]
    )
    return KnowledgeEntry(title=invoice.invoice_number, content=content, metadata={'kind': 'invoice', 'status': invoice.status})


def _estimate_entry(estimate: Estimate) -> KnowledgeEntry:
    services = ', '.join(service.name for service in estimate.services.all()) or 'None'
    content = '\n'.join(
        [
            f'Estimate: {estimate.estimate_number}',
            f'Customer: {estimate.customer.full_name}',
            f'Vehicle: {estimate.vehicle.registration_number}',
            f'Status: {estimate.get_status_display()}',
            f'Services: {services}',
            f'Parts: {estimate.parts_amount}',
            f'Labor: {estimate.labor_amount}',
            f'Discount: {estimate.discount_amount}',
            f'Tax: {estimate.tax_amount}',
            f'Total: {estimate.total}',
            f'Validity: {estimate.validity_date or "N/A"}',
        ]
    )
    return KnowledgeEntry(title=estimate.estimate_number, content=content, metadata={'kind': 'estimate', 'status': estimate.status})


def _stock_movement_entry(movement: StockMovement) -> KnowledgeEntry:
    content = '\n'.join(
        [
            f'Stock Movement for {movement.part.name}',
            f'Type: {movement.get_movement_type_display()}',
            f'Quantity: {movement.quantity}',
            f'Reference: {movement.reference or "N/A"}',
            f'Notes: {movement.notes or "N/A"}',
            f'Recorded By: {movement.recorded_by.get_full_name() if movement.recorded_by else "N/A"}',
        ]
    )
    return KnowledgeEntry(title=f'{movement.part.part_number}-{movement.id}', content=content, metadata={'kind': 'stock_movement'})


def _jobcard_status_log_entry(log: JobCardStatusLog) -> KnowledgeEntry:
    content = '\n'.join(
        [
            f'Job Card Status Change: {log.job_card.job_number}',
            f'Old Status: {log.old_status}',
            f'New Status: {log.new_status}',
            f'Note: {log.note or "N/A"}',
            f'Changed By: {log.changed_by.get_full_name() if log.changed_by else "N/A"}',
        ]
    )
    return KnowledgeEntry(title=f'{log.job_card.job_number}-{log.id}', content=content, metadata={'kind': 'jobcard_status_log'})


def knowledge_entry_for_instance(instance) -> KnowledgeEntry | None:
    if isinstance(instance, Customer):
        return _customer_entry(instance)
    if isinstance(instance, Vehicle):
        return _vehicle_entry(instance)
    if isinstance(instance, JobCard):
        return _jobcard_entry(instance)
    if isinstance(instance, Service):
        return _service_entry(instance)
    if isinstance(instance, Part):
        return _part_entry(instance)
    if isinstance(instance, Invoice):
        return _invoice_entry(instance)
    if isinstance(instance, Estimate):
        return _estimate_entry(instance)
    if isinstance(instance, StockMovement):
        return _stock_movement_entry(instance)
    if isinstance(instance, JobCardStatusLog):
        return _jobcard_status_log_entry(instance)
    return None


def index_instance(instance) -> KnowledgeDocument | None:
    entry = knowledge_entry_for_instance(instance)
    if entry is None:
        return None
    return _upsert_knowledge(instance, entry)


def index_related_objects(instance) -> None:
    if isinstance(instance, Customer):
        for vehicle in instance.vehicles.all():
            index_instance(vehicle)
        for jobcard in instance.jobcards.all():
            index_instance(jobcard)
        for invoice in Invoice.objects.filter(job_card__customer=instance).select_related('job_card__customer', 'job_card__vehicle').prefetch_related('lines'):
            index_instance(invoice)
    elif isinstance(instance, Vehicle):
        for jobcard in instance.jobcards.all():
            index_instance(jobcard)
        for invoice in Invoice.objects.filter(job_card__vehicle=instance).select_related('job_card__customer', 'job_card__vehicle').prefetch_related('lines'):
            index_instance(invoice)
    elif isinstance(instance, JobCard):
        related_invoice = getattr(instance, 'invoice', None)
        if related_invoice:
            index_instance(related_invoice)
    elif isinstance(instance, Service):
        for jobcard in instance.jobcards.all():
            index_instance(jobcard)
        for line in InvoiceLine.objects.filter(service=instance).select_related('invoice__job_card__customer', 'invoice__job_card__vehicle'):
            index_instance(line.invoice)
    elif isinstance(instance, Part):
        for movement in instance.movements.all():
            index_instance(movement)
        for line in InvoiceLine.objects.filter(part=instance).select_related('invoice__job_card__customer', 'invoice__job_card__vehicle'):
            index_instance(line.invoice)
    elif isinstance(instance, Invoice):
        for line in instance.lines.all():
            if line.service_id:
                index_instance(line.service)
            if line.part_id:
                index_instance(line.part)
    elif isinstance(instance, Estimate):
        if instance.job_card_id:
            index_instance(instance.job_card)


def delete_instance(instance) -> None:
    delete_knowledge(instance)


def rebuild_knowledge_base() -> dict[str, int]:
    counts = {'customers': 0, 'vehicles': 0, 'jobcards': 0, 'services': 0, 'parts': 0, 'invoices': 0, 'estimates': 0, 'stock_movements': 0, 'status_logs': 0}
    models_to_index = [
        (Customer, 'customers'),
        (Vehicle, 'vehicles'),
        (JobCard, 'jobcards'),
        (Service, 'services'),
        (Part, 'parts'),
        (Invoice, 'invoices'),
        (Estimate, 'estimates'),
        (StockMovement, 'stock_movements'),
        (JobCardStatusLog, 'status_logs'),
    ]

    KnowledgeDocument.objects.all().delete()

    for model, key in models_to_index:
        queryset = model.objects.all()
        if model is Invoice:
            queryset = queryset.select_related('job_card__customer', 'job_card__vehicle').prefetch_related('lines')
        elif model is Estimate:
            queryset = queryset.select_related('customer', 'vehicle', 'job_card').prefetch_related('services')
        elif model is JobCard:
            queryset = queryset.select_related('customer', 'vehicle', 'assigned_mechanic').prefetch_related('services')
        elif model is Vehicle:
            queryset = queryset.select_related('customer')
        elif model is Customer:
            queryset = queryset.prefetch_related('vehicles', 'jobcards')
        elif model is StockMovement:
            queryset = queryset.select_related('part', 'recorded_by')
        elif model is JobCardStatusLog:
            queryset = queryset.select_related('job_card', 'changed_by')

        for instance in queryset.iterator(chunk_size=200):
            if index_instance(instance):
                counts[key] += 1

    return counts


_STOP_WORDS = {
    'a', 'an', 'and', 'are', 'as', 'at', 'be', 'been', 'by', 'can', 'could',
    'do', 'does', 'for', 'from', 'how', 'i', 'in', 'is', 'it', 'me', 'my',
    'of', 'on', 'or', 'our', 'please', 'should', 'tell', 'that', 'the',
    'their', 'them', 'there', 'this', 'to', 'was', 'we', 'what', 'when',
    'where', 'which', 'who', 'why', 'with', 'would', 'you', 'your',
}

_SYNONYMS = {
    'brakes': 'brake', 'pads': 'pad', 'tyres': 'tire', 'tyre': 'tire',
    'tires': 'tire', 'automobile': 'vehicle', 'automobiles': 'vehicle',
    'cars': 'car', 'vehicles': 'vehicle', 'motors': 'engine',
    'mechanics': 'mechanic', 'technicians': 'technician',
    'repairs': 'repair', 'servicing': 'service', 'services': 'service',
    'batteries': 'battery', 'filters': 'filter',
}


def _search_tokens(text: str) -> list[str]:
    tokens = _tokenize(text)
    normalized = []
    for token in tokens:
        if token in _STOP_WORDS:
            continue
        token = _SYNONYMS.get(token, token)
        if len(token) > 4 and token.endswith('ies'):
            token = token[:-3] + 'y'
        elif len(token) > 4 and token.endswith('s') and not token.endswith('ss'):
            token = token[:-1]
        normalized.append(token)
    return normalized


def search_knowledge(
    question: str,
    limit: int = 8,
    allowed_kinds: set[str] | None = None,
) -> list[KnowledgeDocument]:
    """Rank indexed workshop documents with lexical BM25 instead of weak hash vectors.

    Groq supplies chat completions, not general-purpose embeddings. The old local
    64-dimension hash vectors caused collisions and returned loosely related records.
    """
    query_terms = _search_tokens(question)
    if not query_terms:
        return []

    queryset = KnowledgeDocument.objects.all()
    if allowed_kinds is not None:
        queryset = queryset.filter(metadata__kind__in=list(allowed_kinds))

    documents = list(queryset.only('id', 'title', 'content', 'metadata'))
    if not documents:
        return []

    tokenized = []
    document_frequency: dict[str, int] = {}
    total_length = 0
    for document in documents:
        title_terms = _search_tokens(document.title)
        content_terms = _search_tokens(document.content)
        terms = title_terms + content_terms
        tokenized.append((document, title_terms, terms))
        total_length += len(terms)
        for term in set(terms):
            document_frequency[term] = document_frequency.get(term, 0) + 1

    average_length = total_length / max(len(documents), 1)
    query_frequency: dict[str, int] = {}
    for term in query_terms:
        query_frequency[term] = query_frequency.get(term, 0) + 1

    scored = []
    for document, title_terms, terms in tokenized:
        frequencies: dict[str, int] = {}
        for term in terms:
            frequencies[term] = frequencies.get(term, 0) + 1
        title_set = set(title_terms)
        score = 0.0
        matched = 0
        doc_length = len(terms)
        for term, qf in query_frequency.items():
            tf = frequencies.get(term, 0)
            if not tf:
                continue
            matched += 1
            idf = math.log(1 + (len(documents) - document_frequency.get(term, 0) + 0.5) /
                           (document_frequency.get(term, 0) + 0.5))
            denominator = tf + 1.2 * (1 - 0.75 + 0.75 * doc_length / max(average_length, 1))
            score += idf * (tf * 2.2 / denominator) * (1 + math.log1p(qf))
            if term in title_set:
                score += idf * 1.5

        # Require a meaningful overlap; a single common word must not retrieve a record.
        if matched == 0:
            continue
        coverage = matched / len(query_frequency)
        score *= 0.5 + min(coverage, 1.0)
        if coverage < 0.25 and matched < 2:
            continue
        scored.append((score, document))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [document for score, document in scored[:limit] if score >= 0.35]


def build_knowledge_context(
    question: str,
    limit: int = 6,
    allowed_kinds: set[str] | None = None,
) -> str:
    documents = search_knowledge(question, limit=limit, allowed_kinds=allowed_kinds)
    if not documents:
        return ''

    lines = ['Relevant indexed workshop records (ranked by text relevance):']
    for document in documents:
        lines.append(f'- {document.title}: {document.content}')
    return '\\n'.join(lines)

def sync_instance(instance) -> None:
    with transaction.atomic():
        indexed = index_instance(instance)
        if indexed is not None:
            index_related_objects(instance)
