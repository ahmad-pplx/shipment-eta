"""Intra-Asia lane: short-sea services between Shanghai, Busan, Yokohama, Singapore and Colombo.

Owned by the Shanghai desk. Most cargo on this lane is transshipment feeding
the long-haul strings, so the rules are about connections at the hub.
"""

from datetime import datetime, timedelta

from ..ports import utc_offset

PORTS_OF_CALL = ("CNSHA", "KRPUS", "JPYOK", "SGSIN", "LKCMB")
HUBS = ("SGSIN", "KRPUS")

# Elapsed hours at sea, keyed by (origin, destination). Services run both ways.
_ONE_WAY = {
    ("CNSHA", "KRPUS"): 30,
    ("CNSHA", "JPYOK"): 52,
    ("KRPUS", "JPYOK"): 34,
    ("CNSHA", "SGSIN"): 96,
    ("KRPUS", "SGSIN"): 118,
    ("SGSIN", "LKCMB"): 104,
}
TRANSIT_HOURS = dict(_ONE_WAY)
TRANSIT_HOURS.update({(b, a): hours for (a, b), hours in _ONE_WAY.items()})

TYPHOON_MONTHS = (7, 8, 9, 10)
TYPHOON_BUFFER_HOURS = 18
MIN_TRANSSHIPMENT_HOURS = 8


def transit_hours(origin: str, destination: str) -> int:
    """Elapsed hours at sea for a port pair. Raises ValueError if there is no service."""
    try:
        return TRANSIT_HOURS[(origin, destination)]
    except KeyError:
        raise ValueError(f"no intra-Asia service from {origin} to {destination}") from None


def typhoon_buffer_hours(departure_local: datetime, origin: str) -> int:
    """Extra hours allowed for sailings in typhoon season. Colombo sailings are exempt."""
    if origin == "LKCMB":
        return 0
    return TYPHOON_BUFFER_HOURS if departure_local.month in TYPHOON_MONTHS else 0


def arrival_local(departure_local: datetime, origin: str, destination: str) -> datetime:
    """Arrival in destination-port local time; ``departure_local`` is origin-port local time."""
    hours = transit_hours(origin, destination) + typhoon_buffer_hours(departure_local, origin)
    departure_utc = departure_local - timedelta(hours=utc_offset(origin))
    return departure_utc + timedelta(hours=hours) + timedelta(hours=utc_offset(destination))


def transshipment_ok(feeder_arrival_local: datetime, onward_departure_local: datetime, hub: str) -> bool:
    """Whether cargo off the feeder can make the onward vessel at the same hub.

    Both times are in the hub's local time. The hub needs
    ``MIN_TRANSSHIPMENT_HOURS`` between the two.
    """
    if hub not in HUBS:
        raise ValueError(f"{hub} is not an intra-Asia hub")
    gap = onward_departure_local - feeder_arrival_local
    return gap >= timedelta(hours=MIN_TRANSSHIPMENT_HOURS)


def latest_feeder_departure(onward_departure_local: datetime, origin: str, hub: str) -> datetime:
    """Latest feeder sailing, in origin local time, that still connects at the hub."""
    if hub not in HUBS:
        raise ValueError(f"{hub} is not an intra-Asia hub")
    must_arrive = onward_departure_local - timedelta(hours=MIN_TRANSSHIPMENT_HOURS)
    arrive_utc = must_arrive - timedelta(hours=utc_offset(hub))
    depart_utc = arrive_utc - timedelta(hours=transit_hours(origin, hub))
    return depart_utc + timedelta(hours=utc_offset(origin))
