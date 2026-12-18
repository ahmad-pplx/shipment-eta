"""Asia to North Europe lane.

Owned by the Rotterdam desk. Routing is via Suez by default; the Cape routing
is used when the carrier announces a diversion.
"""

from datetime import date, datetime, timedelta

from ..ports import utc_offset

LOAD_PORTS = ("CNSHA", "SGSIN", "LKCMB")
DISCHARGE_PORTS = ("NLRTM", "DEHAM", "GBFXT")

# Elapsed hours at sea via Suez, keyed by (origin, destination).
SUEZ_HOURS = {
    ("CNSHA", "NLRTM"): 744,
    ("CNSHA", "DEHAM"): 792,
    ("CNSHA", "GBFXT"): 720,
    ("SGSIN", "NLRTM"): 552,
    ("SGSIN", "DEHAM"): 600,
    ("SGSIN", "GBFXT"): 528,
    ("LKCMB", "NLRTM"): 432,
    ("LKCMB", "DEHAM"): 480,
    ("LKCMB", "GBFXT"): 408,
}

CAPE_EXTRA_HOURS = 264


def transit_hours(origin: str, destination: str, via: str = "suez") -> int:
    """Elapsed hours at sea for a port pair. ``via`` is "suez" or "cape"."""
    try:
        hours = SUEZ_HOURS[(origin, destination)]
    except KeyError:
        raise ValueError(f"no service from {origin} to {destination}") from None
    if via == "suez":
        return hours
    if via == "cape":
        return hours + CAPE_EXTRA_HOURS
    raise ValueError(f"unknown routing: {via!r}")


def arrival_local(departure_local: datetime, origin: str, destination: str, via: str = "suez") -> datetime:
    """Arrival in discharge-port local time; ``departure_local`` is load-port local time."""
    hours = transit_hours(origin, destination, via)
    departure_utc = departure_local - timedelta(hours=utc_offset(origin))
    return departure_utc + timedelta(hours=hours + utc_offset(destination))


def eta_window(arrival: datetime, hours: int = 12):
    """Earliest and latest berthing time quoted to customers, around the ETA."""
    if hours <= 0:
        raise ValueError("hours must be positive")
    half = timedelta(hours=hours)
    return arrival - half, arrival + half


def free_time_expiry(discharge: date, free_days: int = 5) -> date:
    """Last free day at the terminal before storage is charged.

    The discharge date is day 0 and is not counted. With ``free_days=5`` a
    container discharged on the 4th has its last free day on the 9th.
    """
    if free_days < 0:
        raise ValueError("free_days must not be negative")
    return discharge + timedelta(days=free_days - 1)


def storage_days(discharge: date, collected: date, free_days: int = 5) -> int:
    """Chargeable storage days for a container collected on ``collected``."""
    if collected < discharge:
        raise ValueError("container cannot be collected before discharge")
    return max((collected - discharge).days - free_days, 0)
