from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

from django.core.cache import cache
from django.db.models import Count, F, Sum
from django.utils import timezone as dj_timezone

from billing.models import Invoice, InvoiceLine
from customers.models import Customer
from inventory.models import Part, StockMovement
from jobcards.models import JobCard
from services.models import Service
from vehicles.models import Vehicle


NEWS_CACHE_KEY = 'workshop_automotive_news_v1'
NEWS_CACHE_SECONDS = 15 * 60


@dataclass(slots=True)
class NewsItem:
    category: str
    title: str
    link: str
    source: str
    summary: str
    published_at: datetime | None = None


def _month_label(value: datetime) -> str:
    return value.strftime('%b %Y')


def _last_month_keys(month_count: int = 6) -> list[str]:
    current = dj_timezone.localdate().replace(day=1)
    keys: list[str] = []
    for _ in range(month_count):
        keys.append(current.strftime('%Y-%m'))
        if current.month == 1:
            current = current.replace(year=current.year - 1, month=12)
        else:
            current = current.replace(month=current.month - 1)
    keys.reverse()
    return keys


def _series_from_month_map(month_map: dict[str, Decimal | int | float], month_count: int = 6) -> list[dict[str, object]]:
    series: list[dict[str, object]] = []
    current = dj_timezone.localdate().replace(day=1)
    months: list[datetime] = []
    for _ in range(month_count):
        months.append(datetime(current.year, current.month, 1))
        if current.month == 1:
            current = current.replace(year=current.year - 1, month=12)
        else:
            current = current.replace(month=current.month - 1)
    months.reverse()
    for month in months:
        key = month.strftime('%Y-%m')
        series.append({'label': _month_label(month), 'value': float(month_map.get(key, 0) or 0)})
    return series


def _monthly_revenue(month_count: int = 6) -> list[dict[str, object]]:
    month_map: dict[str, Decimal] = defaultdict(Decimal)
    invoices = Invoice.objects.filter(status=Invoice.STATUS_PAID).values_list('issued_at', 'total_amount')
    for issued_at, total_amount in invoices:
        if issued_at:
            month_map[issued_at.strftime('%Y-%m')] += Decimal(str(total_amount or 0))
    return _series_from_month_map(month_map, month_count)


def _monthly_profit(month_count: int = 6) -> list[dict[str, object]]:
    month_map: dict[str, Decimal] = defaultdict(Decimal)
    lines = (
        InvoiceLine.objects.filter(invoice__status=Invoice.STATUS_PAID)
        .select_related('invoice', 'part')
        .values_list('invoice__issued_at', 'line_total', 'line_type', 'quantity', 'part__unit_cost')
    )
    for issued_at, line_total, line_type, quantity, unit_cost in lines:
        if not issued_at:
            continue
        revenue = Decimal(str(line_total or 0))
        part_cost = Decimal('0')
        if line_type == InvoiceLine.LINE_PART and unit_cost is not None:
            part_cost = Decimal(str(quantity or 0)) * Decimal(str(unit_cost or 0))
        month_map[issued_at.strftime('%Y-%m')] += revenue - part_cost
    return _series_from_month_map(month_map, month_count)


def _monthly_completed_jobs(month_count: int = 6) -> list[dict[str, object]]:
    month_map: dict[str, int] = defaultdict(int)
    jobs = JobCard.objects.filter(status__in=[JobCard.STATUS_COMPLETED, JobCard.STATUS_DELIVERED]).values_list('updated_at', flat=True)
    for updated_at in jobs:
        if updated_at:
            month_map[updated_at.strftime('%Y-%m')] += 1
    return _series_from_month_map(month_map, month_count)


def _monthly_customer_growth(month_count: int = 6) -> list[dict[str, object]]:
    month_map: dict[str, int] = defaultdict(int)
    customers = Customer.objects.values_list('created_at', flat=True)
    for created_at in customers:
        if created_at:
            month_map[created_at.strftime('%Y-%m')] += 1
    return _series_from_month_map(month_map, month_count)


def _service_distribution(limit: int = 8) -> list[dict[str, object]]:
    rows = Service.objects.annotate(job_count=Count('jobcards')).order_by('-job_count', 'name')[:limit]
    return [{'label': service.name, 'value': int(service.job_count or 0)} for service in rows]


def _brand_distribution(limit: int = 8) -> list[dict[str, object]]:
    rows = Vehicle.objects.values('brand').annotate(value=Count('jobcards')).order_by('-value', 'brand')[:limit]
    return [{'label': row['brand'] or 'Unknown', 'value': int(row['value'] or 0)} for row in rows]


def _mechanic_performance(limit: int = 8) -> list[dict[str, object]]:
    rows = (
        JobCard.objects.filter(assigned_mechanic__isnull=False)
        .values('assigned_mechanic__username', 'assigned_mechanic__first_name', 'assigned_mechanic__last_name')
        .annotate(value=Count('id'))
        .order_by('-value', 'assigned_mechanic__username')[:limit]
    )
    result: list[dict[str, object]] = []
    for row in rows:
        name = ' '.join(filter(None, [row['assigned_mechanic__first_name'], row['assigned_mechanic__last_name']])) or row['assigned_mechanic__username'] or 'Mechanic'
        result.append({'label': name, 'value': int(row['value'] or 0)})
    return result


def _inventory_status() -> dict[str, object]:
    low_stock_qs = Part.objects.filter(quantity_on_hand__lte=F('reorder_level')).order_by('quantity_on_hand', 'name')
    return {
        'low_stock_count': low_stock_qs.count(),
        'healthy_stock_count': Part.objects.exclude(quantity_on_hand__lte=F('reorder_level')).count(),
        'low_stock_parts': list(low_stock_qs.values('part_number', 'name', 'quantity_on_hand', 'reorder_level', 'unit_cost')[:8]),
    }


def _core_metrics() -> dict[str, object]:
    revenue = Invoice.objects.filter(status=Invoice.STATUS_PAID).aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    part_cost = Decimal('0')
    for line in InvoiceLine.objects.filter(invoice__status=Invoice.STATUS_PAID).select_related('part'):
        if line.line_type == InvoiceLine.LINE_PART and line.part_id:
            part_cost += Decimal(str(line.quantity or 0)) * Decimal(str(line.part.unit_cost or 0))
    gross_profit = Decimal(str(revenue)) - part_cost
    active_jobs = JobCard.objects.exclude(status__in=[JobCard.STATUS_DELIVERED, JobCard.STATUS_CANCELLED]).count()
    completed_jobs = JobCard.objects.filter(status__in=[JobCard.STATUS_COMPLETED, JobCard.STATUS_DELIVERED]).count()
    return {
        'revenue': revenue,
        'gross_profit': gross_profit,
        'active_jobs': active_jobs,
        'completed_jobs': completed_jobs,
        'customers': Customer.objects.count(),
        'vehicles': Vehicle.objects.count(),
        'low_stock': Part.objects.filter(quantity_on_hand__lte=F('reorder_level')).count(),
    }


def _trend_cards() -> list[dict[str, object]]:
    current_window = dj_timezone.now() - timedelta(days=30)
    previous_window = current_window - timedelta(days=30)

    current_revenue = Invoice.objects.filter(status=Invoice.STATUS_PAID, issued_at__gte=current_window).aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    previous_revenue = Invoice.objects.filter(status=Invoice.STATUS_PAID, issued_at__gte=previous_window, issued_at__lt=current_window).aggregate(total=Sum('total_amount'))['total'] or Decimal('0')

    if previous_revenue:
        revenue_growth = ((Decimal(str(current_revenue)) - Decimal(str(previous_revenue))) / Decimal(str(previous_revenue))) * 100
        revenue_growth_display = f'{revenue_growth:.1f}%'
    else:
        revenue_growth_display = 'N/A'

    completed_jobs = JobCard.objects.filter(status__in=[JobCard.STATUS_COMPLETED, JobCard.STATUS_DELIVERED])
    repair_days: list[float] = []
    for job in completed_jobs.values_list('created_at', 'updated_at'):
        created_at, updated_at = job
        if created_at and updated_at:
            repair_days.append((updated_at - created_at).total_seconds() / 86400)

    weekday_counts: Counter[int] = Counter()
    for created_at in JobCard.objects.values_list('created_at', flat=True):
        if created_at:
            weekday_counts[created_at.weekday()] += 1
    busiest_weekday = None
    if weekday_counts:
        busiest_weekday = [
            'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
        ][weekday_counts.most_common(1)[0][0]]

    return [
        {
            'label': 'Revenue growth vs last month',
            'value': revenue_growth_display,
            'detail': 'Based on paid invoices from the last 30 days.',
        },
        {
            'label': 'Average repair time',
            'value': f'{(sum(repair_days) / len(repair_days)):.1f} days' if repair_days else 'N/A',
            'detail': 'Estimated from completed job card timestamps.',
        },
        {
            'label': 'Busiest day',
            'value': busiest_weekday or 'N/A',
            'detail': 'Weekday with the highest job-card volume.',
        },
    ]


def _popular_services(limit: int = 5) -> list[str]:
    return [f'{service.name} ({service.job_count or 0})' for service in Service.objects.annotate(job_count=Count('jobcards')).order_by('-job_count', 'name')[:limit]]


def _top_vehicles(limit: int = 5) -> list[str]:
    return [
        f'{row[0]} - {row[1]} {row[2]} ({row[3]})'
        for row in Vehicle.objects.annotate(job_count=Count('jobcards')).order_by('-job_count', 'registration_number').values_list('registration_number', 'brand', 'model_name', 'job_count')[:limit]
    ]


def _retention_summary() -> str:
    total_customers = Customer.objects.count()
    if not total_customers:
        return 'No customer history yet.'
    repeat_customers = Customer.objects.annotate(job_count=Count('jobcards')).filter(job_count__gte=2).count()
    return f'{(repeat_customers / total_customers) * 100:.1f}% of customers have returned for more than one job card.'


def _inventory_turnover_summary() -> str:
    stock_outs = StockMovement.objects.filter(movement_type=StockMovement.MOVEMENT_OUT).aggregate(total=Sum('quantity'))['total'] or 0
    average_stock = Part.objects.aggregate(total=Sum('quantity_on_hand'))['total'] or 0
    if not average_stock:
        return 'Inventory turnover cannot be calculated until stock is recorded.'
    return f'Estimated stock turnover is {float(stock_outs) / float(average_stock):.2f}x based on recorded stock-out movements.'


def _fastest_growing_services(limit: int = 5) -> list[str]:
    current_window = dj_timezone.now() - timedelta(days=30)
    previous_window = current_window - timedelta(days=30)
    current_counts = Counter()
    previous_counts = Counter()

    for name in JobCard.objects.filter(created_at__gte=current_window).values_list('services__name', flat=True):
        if name:
            current_counts[name] += 1
    for name in JobCard.objects.filter(created_at__gte=previous_window, created_at__lt=current_window).values_list('services__name', flat=True):
        if name:
            previous_counts[name] += 1

    deltas = []
    for service_name, count in current_counts.items():
        deltas.append((service_name, count - previous_counts.get(service_name, 0)))
    deltas.sort(key=lambda item: item[1], reverse=True)
    return [f'{name} ({delta:+d})' for name, delta in deltas[:limit]]


def _frequently_replaced_parts(limit: int = 5) -> list[str]:
    rows = InvoiceLine.objects.filter(line_type=InvoiceLine.LINE_PART).values('description').annotate(value=Count('id')).order_by('-value', 'description')[:limit]
    return [f'{row["description"]} ({row["value"]})' for row in rows]


def build_dashboard_context(role: str) -> dict[str, object]:
    metrics = _core_metrics()
    inventory = _inventory_status()

    shared_charts = {
        'monthlyJobs': _monthly_completed_jobs(),
        'customerGrowth': _monthly_customer_growth(),
        'serviceDistribution': _service_distribution(),
        'brandDistribution': _brand_distribution(),
        'mechanicPerformance': _mechanic_performance(),
    }
    finance_charts = {
        'monthlyRevenue': _monthly_revenue(),
        'monthlyProfit': _monthly_profit(),
    }

    if role in {'admin', 'manager'}:
        chart_data = {**finance_charts, **shared_charts}
    elif role == 'mechanic':
        chart_data = {
            'monthlyJobs': shared_charts['monthlyJobs'],
            'serviceDistribution': shared_charts['serviceDistribution'],
            'brandDistribution': shared_charts['brandDistribution'],
            'mechanicPerformance': shared_charts['mechanicPerformance'],
        }
    else:
        chart_data = {
            'monthlyJobs': shared_charts['monthlyJobs'],
            'customerGrowth': shared_charts['customerGrowth'],
            'serviceDistribution': shared_charts['serviceDistribution'],
            'brandDistribution': shared_charts['brandDistribution'],
        }

    role_map = {
        'admin': {
            'title': 'Owner Command Center',
            'summary': 'System-wide visibility into revenue, profit, operations, stock, and workshop performance.',
            'primary_label': 'Monthly revenue',
            'primary_value': metrics['revenue'],
            'secondary_label': 'Estimated gross profit',
            'secondary_value': metrics['gross_profit'],
        },
        'manager': {
            'title': 'Operations Dashboard',
            'summary': 'Track jobs, revenue trends, service mix, and inventory health in one place.',
            'primary_label': 'Completed jobs',
            'primary_value': metrics['completed_jobs'],
            'secondary_label': 'Low stock parts',
            'secondary_value': inventory['low_stock_count'],
        },
        'receptionist': {
            'title': 'Front Desk Dashboard',
            'summary': 'Coordinate customers, vehicles, active jobs, and workshop handoffs.',
            'primary_label': 'Active jobs',
            'primary_value': metrics['active_jobs'],
            'secondary_label': 'Registered customers',
            'secondary_value': metrics['customers'],
        },
        'mechanic': {
            'title': 'Mechanic Workspace',
            'summary': 'Focus on assigned work, repair progress, and parts availability.',
            'primary_label': 'Assigned jobs',
            'primary_value': metrics['active_jobs'],
            'secondary_label': 'Low stock parts',
            'secondary_value': inventory['low_stock_count'],
        },
    }

    dashboard = role_map.get(role, role_map['receptionist']).copy()
    dashboard.update(
        {
            'role': role,
            'metrics': metrics,
            'inventory': inventory,
            'chart_data': chart_data,
            'trend_cards': _trend_cards(),
            'popular_services': _popular_services(),
            'top_vehicles': _top_vehicles(),
            'retention_summary': _retention_summary(),
            'inventory_turnover_summary': _inventory_turnover_summary(),
            'fastest_growing_services': _fastest_growing_services(),
            'frequently_replaced_parts': _frequently_replaced_parts(),
            'reminders': get_upcoming_service_reminders(),
        }
    )
    return dashboard


def build_reports_context() -> dict[str, object]:
    context = build_dashboard_context('admin')
    context['title'] = 'Reports & Analytics'
    context['summary'] = 'Detailed workshop performance, revenue trends, and operational insights.'
    return context


def _fetch_rss_feed(url: str, category: str, source: str, limit: int = 4) -> list[NewsItem]:
    request = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urlopen(request, timeout=12) as response:
            payload = response.read()
    except (HTTPError, URLError, TimeoutError, OSError):
        return []

    try:
        root = ET.fromstring(payload)
    except ET.ParseError:
        return []

    results: list[NewsItem] = []
    for item in root.findall('.//item')[:limit]:
        title = (item.findtext('title') or 'Untitled story').strip()
        link = (item.findtext('link') or '').strip()
        summary = (item.findtext('description') or '').strip()
        pub_date_text = (item.findtext('pubDate') or '').strip()
        published_at = None
        if pub_date_text:
            try:
                published_at = parsedate_to_datetime(pub_date_text)
                if published_at.tzinfo is None:
                    published_at = published_at.replace(tzinfo=timezone.utc)
            except (TypeError, ValueError):
                published_at = None
        results.append(NewsItem(category=category, title=title, link=link, source=source, summary=summary[:240], published_at=published_at))
    return results


def get_upcoming_service_reminders() -> list[dict[str, str]]:
    reminders: list[dict[str, str]] = []
    vehicles = Vehicle.objects.select_related('customer').prefetch_related('jobcards').order_by('-created_at')[:25]

    now = dj_timezone.localdate()
    for v in vehicles:
        last_job = v.jobcards.filter(status='completed').first()
        days_since = (now - last_job.created_at.date()).days if (last_job and last_job.created_at) else 180

        customer_name = v.customer.full_name if v.customer else 'Walk-in Customer'
        customer_phone = v.customer.phone_number if v.customer else 'N/A'

        if days_since > 90:
            reminders.append({
                'vehicle': f"{v.brand} {v.model_name} ({v.registration_number})",
                'customer': customer_name,
                'phone': customer_phone,
                'service_due': 'Engine Oil & Filter Maintenance',
                'priority': 'High' if days_since > 150 else 'Medium',
                'days_overdue': str(max(0, days_since - 90)),
                'last_serviced': last_job.created_at.strftime('%Y-%m-%d') if (last_job and last_job.created_at) else 'No record'
            })
        if v.fuel_type == 'electric' and days_since > 120:
            reminders.append({
                'vehicle': f"{v.brand} {v.model_name} ({v.registration_number})",
                'customer': customer_name,
                'phone': customer_phone,
                'service_due': 'EV Battery & High-Voltage Diagnostics',
                'priority': 'Medium',
                'days_overdue': str(max(0, days_since - 120)),
                'last_serviced': last_job.created_at.strftime('%Y-%m-%d') if (last_job and last_job.created_at) else 'No record'
            })

    return reminders


def _calendar_month_revenue_summary() -> str:
    """Return paid-invoice revenue for this and the previous calendar month."""
    today = dj_timezone.localdate()
    current_start = today.replace(day=1)
    if current_start.month == 12:
        next_start = current_start.replace(year=current_start.year + 1, month=1)
    else:
        next_start = current_start.replace(month=current_start.month + 1)
    if current_start.month == 1:
        previous_start = current_start.replace(year=current_start.year - 1, month=12)
    else:
        previous_start = current_start.replace(month=current_start.month - 1)

    current_paid = Invoice.objects.filter(
        status=Invoice.STATUS_PAID,
        paid_at__date__gte=current_start,
        paid_at__date__lt=next_start,
    )
    previous_paid = Invoice.objects.filter(
        status=Invoice.STATUS_PAID,
        paid_at__date__gte=previous_start,
        paid_at__date__lt=current_start,
    )
    current_total = current_paid.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    previous_total = previous_paid.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    current_count = current_paid.count()
    previous_count = previous_paid.count()

    if previous_total > 0:
        change = ((current_total - previous_total) / previous_total) * Decimal('100')
        comparison = f'{change:+.1f}% compared with the previous calendar month'
    elif current_total > 0:
        comparison = 'no previous-month paid revenue is available for comparison'
    else:
        comparison = 'no previous-month paid revenue is available for comparison'

    return '\\n'.join([
        f'Current calendar month ({current_start:%B %Y}) paid revenue: {current_total}',
        f'Paid invoices this month: {current_count}',
        f'Previous calendar month ({previous_start:%B %Y}) paid revenue: {previous_total}',
        f'Paid invoices previous month: {previous_count}',
        f'Month-over-month paid revenue change: {comparison}',
        'Revenue here counts invoices marked paid by their payment date; unpaid and partially paid invoices are excluded.',
    ])


def build_analytics_context(role: str = 'admin') -> str:
    dashboard = build_dashboard_context(role)
    metrics = dashboard['metrics']
    lines = [
        _calendar_month_revenue_summary(),
        '',
        f"All-time paid revenue: {metrics['revenue']}",
        f"Estimated gross profit: {metrics['gross_profit']}",
        f"Completed jobs: {metrics['completed_jobs']}",
        f"Active jobs: {metrics['active_jobs']}",
        f"Customers: {metrics['customers']}",
        f"Vehicles: {metrics['vehicles']}",
        f"Low stock parts: {metrics['low_stock']}",
        '',
        'Trends:',
    ]
    for trend in dashboard['trend_cards']:
        lines.append(f"- {trend['label']}: {trend['value']} ({trend['detail']})")
    lines.append('')
    lines.append('Popular services: ' + ', '.join(dashboard['popular_services']) if dashboard['popular_services'] else 'Popular services: unavailable')
    lines.append('Top serviced vehicles: ' + ', '.join(dashboard['top_vehicles']) if dashboard['top_vehicles'] else 'Top serviced vehicles: unavailable')
    lines.append('Retention: ' + dashboard['retention_summary'])
    lines.append('Inventory turnover: ' + dashboard['inventory_turnover_summary'])
    return '\n'.join(lines)


def build_reminders_brief() -> str:
    items = get_upcoming_service_reminders()
    if not items:
        return 'No vehicle service reminders currently pending.'
    return 'Upcoming vehicle maintenance due:\n' + '\n'.join(f"- [{item['priority']}] {item['vehicle']} ({item['customer']}) — {item['service_due']}" for item in items[:8])

