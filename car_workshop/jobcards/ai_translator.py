from __future__ import annotations

import re


def translate_mechanic_notes(technical_notes: str | None, complaint: str | None = None) -> str:
    """
    AI Technical Note-to-Customer Translator.
    Translates raw mechanic technical jargon into a clear, reassuring, plain-English update for customers.
    """
    if not technical_notes and not complaint:
        return "Your vehicle is currently undergoing standard diagnostic checks by our certified technicians."

    text = f"{complaint or ''} {technical_notes or ''}".lower()
    translations: list[str] = []

    # Keyword Pattern Mapping to Customer Reassurances
    patterns = [
        (r'oil|filter|lube', "Engine oil & filtration service has been completed for peak engine lubrication."),
        (r'brake|pad|rotor|caliper|fluid', "Braking system inspected, fluid replenished, and pads checked for smooth stopping power."),
        (r'battery|voltage|alternator|charge', "Electrical system and battery health verified for dependable starting."),
        (r'misfire|spark|ignition|p0300|p0301', "Ignition system tuned to eliminate engine misfires and restore smooth acceleration."),
        (r'coolant|radiator|thermostat|overheat', "Cooling system inspected and pressure-tested to maintain optimal operating temperature."),
        (r'tire|align|wheel|balance|suspension|bushing', "Steering, suspension, and tire balance adjusted for maximum driving stability and comfort."),
        (r'transmission|gear|clutch|fluid', "Transmission system inspected and serviced for smooth gear shifts."),
        (r'ac|air cond|freon|refrigerant', "Climate control & A/C system recharged for icy-cold cabin ventilation."),
        (r'ev|cell|high voltage|inverter', "EV high-voltage battery diagnostic & cell balancing completed for maximum electric range."),
    ]

    for pattern, customer_text in patterns:
        if re.search(pattern, text):
            translations.append(customer_text)

    if not translations:
        if technical_notes:
            clean_notes = re.sub(r'[\r\n]+', ' ', technical_notes).strip()
            return f"Technician Update: '{clean_notes}' — All components inspected and verified to factory standards."
        return "Our mechanics are currently performing a multi-point inspection to ensure your vehicle is safe and road-ready."

    return " ".join(translations[:2])
