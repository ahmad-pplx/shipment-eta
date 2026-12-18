"""Pacific air bridge: expedited air freight for urgent parts.

Owned by the Chicago desk. Freighters leave Shanghai and Hong Kong, stop at
Anchorage and terminate at the Chicago ramp. Used when an ocean shipment
would miss a customer commitment.
"""

import math
from datetime import date, datetime, timedelta

from ..ports import get_port, utc_offset

BLOCK_HOURS = {
    ("CNSHA", "USANC"): 9.5,
    ("HKHKG", "USANC"): 10.5,
    ("USANC", "USCHI"): 5.5,
    ("CNSHA", "USCHI"): 17.0,
    ("HKHKG", "USCHI"): 18.0,
}

# Hours from tender at the origin shed to wheels-up.
TENDER_TO_DEPARTURE_HOURS = 4
# Hours from touchdown to cargo being available at the destination ramp.
RAMP_HANDLING_HOURS = 6
# Cargo available at or after this hour is promised for the next day.
SAME_DAY_CUTOFF_HOUR = 15

VOLUMETRIC_DIVISOR_CM3_PER_KG = 6000


def block_hours(origin: str, destination: str) -> float:
    """Gate-to-gate flying time for a sector, including the Anchorage stop."""
    try:
        return BLOCK_HOURS[(origin, destination)]
    except KeyError:
        raise ValueError(f"no air bridge sector {origin} to {destination}") from None


def flight_arrival_local(departure_local: datetime, origin: str, destination: str) -> datetime:
    """Touchdown in destination local time for a departure in origin local time."""
    departure_utc = departure_local - timedelta(hours=utc_offset(origin))
    return departure_utc + timedelta(hours=block_hours(origin, destination) + utc_offset(destination))


def _clock_gap(origin: str, destination: str) -> float:
    return utc_offset(destination) % 24 - utc_offset(origin) % 24


def delivery_promise_date(tendered_local: datetime, origin: str, destination: str) -> date:
    """Date at the destination on which the parts are promised to the customer.

    ``tendered_local`` is the handover at the origin shed, in origin local
    time. The cargo is available after the tender-to-departure time, the
    flight and ramp handling. It is promised for that destination date, or for
    the next day when it becomes available at or after 15:00.
    """
    hours = TENDER_TO_DEPARTURE_HOURS + block_hours(origin, destination) + RAMP_HANDLING_HOURS
    available = tendered_local + timedelta(hours=hours + _clock_gap(origin, destination))
    if available.hour >= SAME_DAY_CUTOFF_HOUR:
        available += timedelta(days=1)
    return available.date()


def chargeable_weight_kg(actual_kg: float, length_cm: float, width_cm: float, height_cm: float) -> float:
    """Chargeable weight: the greater of actual and volumetric weight, rounded up to half a kilogram."""
    volumetric = length_cm * width_cm * height_cm / VOLUMETRIC_DIVISOR_CM3_PER_KG
    return math.ceil(max(actual_kg, volumetric) * 2) / 2


def customs_release_time(arrival_local: datetime) -> datetime:
    """When customs releases the cargo, on the arrival airport's clock.

    Arrivals before 14:00 on a working day are released at 17:00 the same day.
    Later arrivals, and weekend arrivals, are released at 09:00 on the next
    working day.
    """
    if arrival_local.weekday() < 5 and arrival_local.hour < 14:
        return arrival_local.replace(hour=17, minute=0, second=0, microsecond=0)
    day = arrival_local + timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day.replace(hour=9, minute=0, second=0, microsecond=0)


def lane_summary(origin: str, destination: str) -> str:
    """One-line label for booking confirmations."""
    block_hours(origin, destination)
    return f"{get_port(origin).name} to {get_port(destination).name} (air bridge)"
