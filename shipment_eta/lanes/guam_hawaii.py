"""Guam and Hawaii lane: US Pacific domestic service.

Owned by the Long Beach desk. Vessels run Oakland, Honolulu, Guam and back.
Cargo moves under domestic bills of lading, so there is no customs filing; the
rules here cover schedule dates, the military cargo cutoff and the rotation.
"""

import math
from datetime import date, datetime, timedelta

from ..ports import get_port

PORTS_OF_CALL = ("USOAK", "USHNL", "GUGUM")

# Elapsed hours at sea per leg.
LEG_HOURS = {
    ("USOAK", "USHNL"): 110,
    ("USHNL", "GUGUM"): 190,
    ("GUGUM", "USHNL"): 190,
    ("USHNL", "USOAK"): 110,
}

MILITARY_CUTOFF_HOURS = 96
PORT_STAY_HOURS = 24


def leg_hours(origin: str, destination: str) -> int:
    """Elapsed hours at sea for one leg. Raises ValueError if the leg is not sailed."""
    try:
        return LEG_HOURS[(origin, destination)]
    except KeyError:
        raise ValueError(f"no sailing from {origin} to {destination}") from None


def arrival_local(departure_local: datetime, origin: str, destination: str) -> datetime:
    """Arrival in destination-port local time; ``departure_local`` is origin-port local time."""
    hours = leg_hours(origin, destination)
    at_utc = departure_local - timedelta(hours=get_port(origin).utc_offset)
    at_utc += timedelta(hours=hours)
    return at_utc + timedelta(hours=get_port(destination).utc_offset)


def arrival_date(departure_local: datetime, origin: str, destination: str) -> date:
    """Calendar date at the destination port on which the vessel arrives."""
    return arrival_local(departure_local, origin, destination).date()


def days_at_sea(origin: str, destination: str) -> int:
    """Elapsed days at sea for a leg, rounded up to a whole day."""
    return math.ceil(leg_hours(origin, destination) / 24)


def calendar_days(departure_local: datetime, origin: str, destination: str) -> int:
    """Days between the sailing date at the origin and the arrival date at the destination.

    This compares two local calendars, so it can differ from ``days_at_sea``
    by a day in either direction.
    """
    return (arrival_date(departure_local, origin, destination) - departure_local.date()).days


def military_cargo_cutoff(departure_local: datetime) -> datetime:
    """Latest gate-in for military household goods, in load-port local time."""
    return departure_local - timedelta(hours=MILITARY_CUTOFF_HOURS)


def rotation_hours(calls) -> int:
    """Hours for a full rotation through ``calls``, including a stay at each port after the first."""
    total = 0
    for origin, destination in zip(calls, calls[1:]):
        total += leg_hours(origin, destination) + PORT_STAY_HOURS
    return total


def schedule_line(departure_local: datetime, origin: str, destination: str) -> str:
    """Line printed on the domestic sailing schedule."""
    arrival = arrival_local(departure_local, origin, destination)
    return (
        f"{get_port(origin).name} to {get_port(destination).name}: sails {departure_local:%a %d %b}, "
        f"{days_at_sea(origin, destination)} days at sea, arrives {arrival:%a %d %b}"
    )
