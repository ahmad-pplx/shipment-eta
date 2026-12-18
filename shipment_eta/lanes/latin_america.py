"""Latin America lane: Asia to the west coast of Mexico and South America.

Owned by the Shanghai desk. Shippers are in Shanghai and Busan, with a small
coastal trade between Valparaiso, Callao and Manzanillo on the same vessels.
"""

import math
from datetime import date, datetime, timedelta

from ..ports import utc_offset

SHIPPER_PORTS = ("CNSHA", "KRPUS", "CLVAP")
DISCHARGE_PORTS = ("MXZLO", "PECLL", "CLVAP")

# Maximum hours perishables may spend at sea before a cold-chain review.
COLD_CHAIN_LIMIT_HOURS = 30 * 24


def _to_utc(local: datetime, port: str) -> datetime:
    return local - timedelta(hours=utc_offset(port))


def _from_utc(moment: datetime, port: str) -> datetime:
    return moment + timedelta(hours=utc_offset(port))


def arrival_local(
    departure_local: datetime, origin: str, destination: str, transit_hours: float
) -> datetime:
    """Arrival in destination-port local time.

    ``departure_local`` is in origin-port local time and ``transit_hours`` is
    the elapsed time at sea.
    """
    if transit_hours < 0:
        raise ValueError("transit_hours must not be negative")
    arrival_utc = _to_utc(departure_local, origin) + timedelta(hours=transit_hours)
    return _from_utc(arrival_utc, destination)


def days_at_sea(transit_hours: float) -> int:
    """Elapsed days at sea, rounded up to a whole day.

    This is elapsed time, not a difference between calendar dates.
    """
    if transit_hours < 0:
        raise ValueError("transit_hours must not be negative")
    return math.ceil(transit_hours / 24)


def shipper_notice_date(arrival_at_destination: datetime, destination: str, shipper_port: str) -> date:
    """Date on the shipper's calendar on which the vessel berths.

    ``arrival_at_destination`` is in destination-port local time. The "arrived"
    notice to the shipper carries this date.
    """
    if shipper_port not in SHIPPER_PORTS:
        raise ValueError(f"{shipper_port} is not a shipper port on this lane")
    lead = utc_offset(shipper_port) - utc_offset(destination)
    if lead > 12:
        lead -= 24
    return (arrival_at_destination + timedelta(hours=lead)).date()


def cold_chain_review_needed(transit_hours: float, perishable: bool) -> bool:
    """Whether a booking needs a cold-chain review before it is confirmed."""
    return perishable and transit_hours > COLD_CHAIN_LIMIT_HOURS


def schedule_line(departure_local: datetime, origin: str, destination: str, transit_hours: float) -> str:
    """Line printed on the sailing schedule sent to shippers."""
    arrival = arrival_local(departure_local, origin, destination, transit_hours)
    return (
        f"{origin}-{destination}: sails {departure_local:%Y-%m-%d}, "
        f"{days_at_sea(transit_hours)} days at sea, arrives {arrival:%Y-%m-%d}"
    )
