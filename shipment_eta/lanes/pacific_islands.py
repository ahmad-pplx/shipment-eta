"""South Pacific island feeder services.

Owned by the Suva desk. Small feeder vessels shuttle between the hubs (Suva,
Honolulu) and the island ports. Legs are short, so schedules are kept as a
fixed table of transit hours per leg.
"""

from datetime import date, datetime, timedelta

from .. import eta

HUBS = ("FJSUV", "USHNL")

# Elapsed hours at sea per feeder leg, keyed by (origin, destination).
LEG_HOURS = {
    ("FJSUV", "WSAPW"): 62,
    ("FJSUV", "TOTBU"): 40,
    ("WSAPW", "ASPPG"): 9,
    ("ASPPG", "WSAPW"): 9,
    ("WSAPW", "TOTBU"): 50,
    ("USHNL", "PFPPT"): 150,
    ("USHNL", "ASPPG"): 148,
    ("PFPPT", "ASPPG"): 82,
}

MIN_CONNECTION_HOURS = 12
BARGE_LIFTS_PER_DAY = 40


def leg_hours(origin: str, destination: str) -> int:
    """Transit hours for a feeder leg. Raises ValueError if the leg is not served."""
    try:
        return LEG_HOURS[(origin, destination)]
    except KeyError:
        raise ValueError(f"no feeder service from {origin} to {destination}") from None


def island_arrival_date(departure_local: datetime, origin: str, destination: str) -> date:
    """Calendar date at the island port on which the feeder arrives.

    ``departure_local`` is in the origin port's local time.
    """
    hours = leg_hours(origin, destination)
    return eta.arrival_date(departure_local, origin, destination, hours)


def feeder_connection_ok(
    mainline_arrival_local: datetime, feeder_departure_local: datetime
) -> bool:
    """Whether cargo off the mainline vessel can make the feeder at the same hub.

    Both times are in the hub's local time. The hub needs
    ``MIN_CONNECTION_HOURS`` between the two.
    """
    gap = feeder_departure_local - mainline_arrival_local
    return gap >= timedelta(hours=MIN_CONNECTION_HOURS)


def barge_days(containers: int) -> int:
    """Working days needed to lighter a shipment ashore where there is no berth."""
    if containers < 0:
        raise ValueError("containers must not be negative")
    full, rest = divmod(containers, BARGE_LIFTS_PER_DAY)
    return full + (1 if rest else 0)


def rotation(start: str, calls) -> list:
    """Legs of a feeder rotation as (origin, destination, hours) tuples."""
    legs = []
    here = start
    for call in calls:
        legs.append((here, call, leg_hours(here, call)))
        here = call
    return legs
