from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from vehicles.models import Vehicle


def calculate_vehicle_health_score(vehicle: Vehicle) -> dict[str, Any]:
    """
    AI Predictive Vehicle Health Scorecard (0 - 100%).
    Computes health score and predictive maintenance failure warnings.
    """
    score = 100
    warnings: list[str] = []

    # 1. Vehicle Age Evaluation
    if vehicle.manufacture_year:
        from django.utils import timezone
        current_year = timezone.now().year
        age = current_year - vehicle.manufacture_year
        if age > 3:
            age_penalty = min((age - 3) * 2, 20)
            score -= age_penalty

    # 2. Inspection Check Items
    if hasattr(vehicle, 'job_cards'):
        latest_inspection = None
        for job in vehicle.job_cards.order_by('-created_at'):
            if hasattr(job, 'has_inspection') and job.has_inspection:
                latest_inspection = job.inspection
                break

        if latest_inspection:
            check_fields = [
                ('engine_oil', 'Engine Oil'),
                ('coolant', 'Coolant'),
                ('brake_fluid', 'Brake Fluid'),
                ('battery', 'Battery'),
                ('brakes', 'Brake Pads & Rotors'),
                ('tires', 'Tires & Tread'),
                ('suspension', 'Suspension Bushings'),
                ('transmission', 'Transmission Fluid'),
            ]
            for field, label in check_fields:
                val = getattr(latest_inspection, field, 'not_checked')
                if val == 'critical':
                    score -= 15
                    warnings.append(f"{label} in CRITICAL condition — immediate replacement required.")
                elif val == 'warning':
                    score -= 6
                    warnings.append(f"{label} showing wear (Warning) — service recommended within 1,500 km.")

    # 3. Overdue Maintenance Check
    from reports.insights import get_upcoming_service_reminders
    reminders = get_upcoming_service_reminders()
    for r in reminders:
        if str(vehicle.registration_number) in str(r.get('vehicle', '')):
            if r.get('priority') == 'High':
                score -= 15
                warnings.append(f"Overdue Maintenance: {r.get('service_due')} ({r.get('days_overdue')} days overdue).")
            else:
                score -= 8
                warnings.append(f"Upcoming Maintenance Due: {r.get('service_due')}.")

    final_score = max(min(score, 100), 10)

    if final_score >= 85:
        category = 'Excellent'
        badge_class = 'bg-success'
    elif final_score >= 70:
        category = 'Good'
        badge_class = 'bg-info text-dark'
    elif final_score >= 50:
        category = 'Fair'
        badge_class = 'bg-warning text-dark'
    else:
        category = 'Critical Attention Required'
        badge_class = 'bg-danger'

    if not warnings:
        warnings.append("All mechanical systems operating within normal factory tolerances.")

    return {
        'score': final_score,
        'category': category,
        'badge_class': badge_class,
        'warnings': warnings,
    }
