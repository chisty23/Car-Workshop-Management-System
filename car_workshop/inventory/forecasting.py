from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import Any

from django.db.models import Sum
from django.utils import timezone

from appointments.models import Appointment
from inventory.models import Part, StockMovement


def get_inventory_forecast() -> list[dict[str, Any]]:
    """
    AI Inventory Stockout & Velocity Forecaster.
    Analyzes historical stock movement velocity (30 days) and upcoming appointments
    (14 days) to calculate days until stockout and recommend reorders.
    """
    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)
    fourteen_days_ahead = now.date() + timedelta(days=14)

    # Count upcoming active appointments in next 14 days as demand multiplier
    upcoming_appointments_count = Appointment.objects.filter(
        appointment_date__gte=now.date(),
        appointment_date__lte=fourteen_days_ahead,
    ).exclude(status__in=[Appointment.STATUS_CANCELLED, Appointment.STATUS_NO_SHOW]).count()

    # Demand multiplier: +5% demand per upcoming appointment
    demand_multiplier = Decimal(1.0) + (Decimal(upcoming_appointments_count) * Decimal('0.05'))

    forecast_results = []

    parts = Part.objects.filter(is_active=True).order_by('name')

    for part in parts:
        # Sum 30-day outgoing stock movements
        out_sum = StockMovement.objects.filter(
            part=part,
            movement_type=StockMovement.MOVEMENT_OUT,
            created_at__gte=thirty_days_ago,
        ).aggregate(total=Sum('quantity'))['total'] or 0

        # Calculate daily velocity (minimum 0.1 for parts with stock)
        historical_daily_velocity = Decimal(out_sum) / Decimal(30)
        projected_daily_velocity = max(historical_daily_velocity * demand_multiplier, Decimal('0.1'))

        current_qty = Decimal(part.quantity_on_hand)
        reorder_level = Decimal(part.reorder_level)

        if current_qty > 0:
            days_until_stockout = int(current_qty / projected_daily_velocity)
        else:
            days_until_stockout = 0

        # Risk Classification & AI Recommendation
        if current_qty <= reorder_level or days_until_stockout <= 5:
            risk_level = 'critical'
            badge_class = 'bg-danger'
            recommended_qty = max(int(reorder_level * 2) - int(current_qty), 10)
            reason = f"Stockout predicted in {days_until_stockout} days. Below reorder threshold ({part.reorder_level})."
        elif days_until_stockout <= 14:
            risk_level = 'warning'
            badge_class = 'bg-warning text-dark'
            recommended_qty = max(int(reorder_level * 1.5) - int(current_qty), 5)
            reason = f"Increased demand expected based on {upcoming_appointments_count} upcoming bookings."
        else:
            risk_level = 'stable'
            badge_class = 'bg-success'
            recommended_qty = 0
            reason = "Stock levels optimal for current repair velocity."

        forecast_results.append({
            'part': part,
            'current_stock': part.quantity_on_hand,
            'reorder_level': part.reorder_level,
            'daily_velocity': round(float(projected_daily_velocity), 2),
            'days_until_stockout': days_until_stockout,
            'risk_level': risk_level,
            'badge_class': badge_class,
            'recommended_reorder_qty': recommended_qty,
            'forecast_reason': reason,
            'estimated_reorder_cost': round(float(part.unit_cost * Decimal(recommended_qty)), 2),
        })

    # Sort so critical stockout risks appear first
    forecast_results.sort(key=lambda x: (0 if x['risk_level'] == 'critical' else 1 if x['risk_level'] == 'warning' else 2, x['days_until_stockout']))

    return forecast_results
