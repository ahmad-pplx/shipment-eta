"""Transatlantic lane: North Europe to the North American east coast.

Owned by the Rotterdam desk. Transit times on this lane are computed from
distance and service speed rather than kept in a table, because the carriers
change speed with the season.
"""

import math
from datetime import datetime, timedelta

from ..ports import get_port, utc_offset

LOAD_PORTS = ("NLRTM", "BEANR", "FRLEH", "GBFXT")
DISCHARGE_PORTS = ("USNYC", "USSAV", "CAHAL")

EARTH_RADIUS_NM = 3440.065
ROUTING_FACTOR = 1.08
WINTER_MONTHS = (11, 12, 1, 2, 3)
WINTER_BUFFER_HOURS = 12


def great_circle_nm(origin: str, destination: str) -> float:
    """Great-circle distance between two ports in nautical miles."""
    a, b = get_port(origin), get_port(destination)
    lat1, lat2 = math.radians(a.lat), math.radians(b.lat)
    dlat = lat2 - lat1
    dlon = math.radians(((b.lon - a.lon + 180) % 360) - 180)
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_NM * math.asin(math.sqrt(h))


def sailing_hours(origin: str, destination: str, speed_knots: float = 18.0) -> float:
    """Elapsed hours at sea at a given service speed, to one decimal place."""
    if speed_knots <= 0:
        raise ValueError("speed_knots must be positive")
    distance = great_circle_nm(origin, destination) * ROUTING_FACTOR
    return round(distance / speed_knots, 1)


def weather_buffer_hours(departure_local: datetime) -> int:
    """Extra hours added to winter sailings (November to March)."""
    return WINTER_BUFFER_HOURS if departure_local.month in WINTER_MONTHS else 0


def arrival_local(
    departure_local: datetime, origin: str, destination: str, speed_knots: float = 18.0
) -> datetime:
    """Arrival in discharge-port local time; ``departure_local`` is load-port local time.

    Uses each port's fixed standard-time offset. Daylight saving time is not
    applied (see README, "Time handling").
    """
    if origin not in LOAD_PORTS:
        raise ValueError(f"{origin} is not a transatlantic load port")
    if destination not in DISCHARGE_PORTS:
        raise ValueError(f"{destination} is not a transatlantic discharge port")
    hours = sailing_hours(origin, destination, speed_knots) + weather_buffer_hours(departure_local)
    arrival_utc = departure_local - timedelta(hours=utc_offset(origin)) + timedelta(hours=hours)
    return arrival_utc + timedelta(hours=utc_offset(destination))


def berth_window(arrival: datetime, tide_restricted: bool = False):
    """Berthing window quoted to the terminal: 6 hours, or 3 if tide restricted."""
    span = timedelta(hours=3 if tide_restricted else 6)
    return arrival, arrival + span
