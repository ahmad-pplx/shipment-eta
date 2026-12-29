"""Arrival time and arrival date for a booked shipment."""

import math
from datetime import date, datetime, timedelta

from .ports import utc_offset


def arrival_datetime(
    departure_local: datetime, origin: str, destination: str, transit_hours: float
) -> datetime:
    """Local time at the destination port when the shipment arrives.

    ``departure_local`` is the departure in the origin port's local time.
    ``origin`` and ``destination`` are port codes; their time zones come from
    the port table. ``transit_hours`` is the elapsed time at sea.
    """
    if transit_hours < 0:
        raise ValueError("transit_hours must not be negative")
    # The offsets are absolute, so their difference is the real clock shift.
    # Do not wrap it into +/-12 hours: that adds a day on eastbound date-line
    # crossings and removes one on westbound ones (issue #42).
    shift = utc_offset(destination) - utc_offset(origin)
    return departure_local + timedelta(hours=transit_hours + shift)


def arrival_date(
    departure_local: datetime, origin: str, destination: str, transit_hours: float
) -> date:
    """Calendar date at the destination port on which the shipment arrives."""
    return arrival_datetime(departure_local, origin, destination, transit_hours).date()


def transit_days(transit_hours: float) -> int:
    """Elapsed days at sea, rounded up to a whole day."""
    if transit_hours < 0:
        raise ValueError("transit_hours must not be negative")
    return math.ceil(transit_hours / 24)
