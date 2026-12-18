"""India and Gulf lane: Colombo and Nhava Sheva to Jebel Ali.

Owned by the Colombo desk. A weekly feeder links the Colombo hub with Nhava
Sheva and Jebel Ali in both directions.
"""

import math
from datetime import date, datetime, timedelta

from ..ports import get_port, utc_offset

PORTS_OF_CALL = ("LKCMB", "INNSA", "AEJEA")

_SAILING_HOURS = {
    frozenset(("LKCMB", "INNSA")): 52,
    frozenset(("INNSA", "AEJEA")): 60,
    frozenset(("LKCMB", "AEJEA")): 118,
}

DOCUMENT_CUTOFF_HOURS = 36

# South-west monsoon surcharge, charged by sailing date.
MONSOON_MONTHS = (6, 7, 8, 9)
MONSOON_SURCHARGE_USD = 120.0


def sailing_hours(origin: str, destination: str) -> int:
    """Published passage time between two ports of call."""
    try:
        return _SAILING_HOURS[frozenset((origin, destination))]
    except KeyError:
        raise ValueError(f"no India and Gulf sailing {origin} to {destination}") from None


def arrival_local(departure_local: datetime, origin: str, destination: str) -> datetime:
    """Arrival in destination local time for a departure in origin local time."""
    departure_utc = departure_local - timedelta(hours=utc_offset(origin))
    return departure_utc + timedelta(hours=sailing_hours(origin, destination) + utc_offset(destination))


def document_cutoff(departure_local: datetime) -> datetime:
    """Latest time shipping instructions can be lodged, in load-port local time."""
    return departure_local - timedelta(hours=DOCUMENT_CUTOFF_HOURS)


def monsoon_surcharge(sailing: date) -> float:
    """Monsoon surcharge in USD per container.

    Applies to sailings dated 1 June to 30 September inclusive. The sailing
    date decides, not the arrival date.
    """
    return MONSOON_SURCHARGE_USD if sailing.month in MONSOON_MONTHS else 0.0


def days_at_sea(origin: str, destination: str) -> int:
    """Elapsed days at sea, rounded up to a whole day."""
    return math.ceil(sailing_hours(origin, destination) / 24)


def schedule_line(departure_local: datetime, origin: str, destination: str) -> str:
    """Schedule line for customer notices."""
    arrival = arrival_local(departure_local, origin, destination)
    return (
        f"{get_port(origin).name} to {get_port(destination).name}: "
        f"sails {departure_local:%a %d %b %H:%M}, arrives {arrival:%a %d %b %H:%M}"
    )
