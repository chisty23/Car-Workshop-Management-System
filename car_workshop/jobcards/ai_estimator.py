from __future__ import annotations

from decimal import Decimal
import re
from typing import Any


def estimate_job_parameters(complaint_text: str | None) -> dict[str, Any]:
    """
    AI Smart Repair Cost & Labor Hour Estimator.
    Parses complaint text to predict suggested labor hours, estimated price range,
    and recommended service types.
    """
    if not complaint_text:
        return {
            'suggested_labor_hours': Decimal('1.00'),
            'price_range_min': Decimal('50.00'),
            'price_range_max': Decimal('100.00'),
            'ai_summary': 'Standard 1-hour diagnostic & general safety inspection recommended.',
        }

    text = complaint_text.lower()
    base_hours = Decimal('1.00')
    min_cost = Decimal('50.00')
    max_cost = Decimal('100.00')
    suggestions: list[str] = []

    # Symptom & Keyword Matrix
    rules = [
        (r'brake|pad|rotor|squeal|grinding', Decimal('1.50'), Decimal('120.00'), Decimal('280.00'), "Brake Pad & Rotor Servicing"),
        (r'oil|filter|fluid|leak', Decimal('0.75'), Decimal('45.00'), Decimal('95.00'), "Full Synthetic Engine Oil Change"),
        (r'misfire|spark|engine noise|p0300|check engine', Decimal('2.00'), Decimal('150.00'), Decimal('350.00'), "Ignition Diagnostic & Spark Plug Replacement"),
        (r'coolant|radiator|overheat', Decimal('1.50'), Decimal('90.00'), Decimal('220.00'), "Cooling System Pressure Test & Flush"),
        (r'ac|cooling|freon|air cond', Decimal('1.25'), Decimal('80.00'), Decimal('180.00'), "A/C Refrigerant Evacuation & Recharge"),
        (r'battery|alternator|starter', Decimal('1.00'), Decimal('110.00'), Decimal('260.00'), "Electrical Charging System Diagnosis"),
        (r'transmission|gear|clutch|slip', Decimal('3.50'), Decimal('300.00'), Decimal('750.00'), "Transmission Inspection & Fluid Replacement"),
        (r'suspension|clunk|bushing|strut', Decimal('2.50'), Decimal('200.00'), Decimal('500.00'), "Suspension & Control Arm Inspection"),
        (r'ev|cell|battery pack|inverter', Decimal('2.00'), Decimal('180.00'), Decimal('450.00'), "EV High-Voltage Battery Diagnostic"),
    ]

    matched_any = False
    for pattern, hrs, cost_min, cost_max, desc in rules:
        if re.search(pattern, text):
            base_hours += hrs
            min_cost += cost_min
            max_cost += cost_max
            suggestions.append(desc)
            matched_any = True

    if not matched_any:
        suggestions.append("General Mechanical & System Diagnostics")

    final_hours = min(base_hours, Decimal('8.00'))

    return {
        'suggested_labor_hours': final_hours,
        'price_range_min': min_cost,
        'price_range_max': max_cost,
        'ai_summary': f"AI Estimated Labor: {final_hours} hrs (${min_cost} - ${max_cost}). Recommended: {', '.join(suggestions[:2])}.",
    }
