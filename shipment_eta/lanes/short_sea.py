"""North Europe short-sea feeders out of the Rotterdam hub.

Owned by the Rotterdam desk. Feeders connect mainline arrivals at Rotterdam
with Felixstowe, Dublin, Hamburg and Oslo.
"""

import math
from datetime import date, datetime, timedelta

from ..ports import get_port, utc_offset

HUB = "NLRTM"
SAILING_HOURS = {"GBFXT": 11, "IEDUB": 38, "DEHAM": 19, "NOOSL": 34}

# Feeder ports outside the EU customs union: cargo moves under a transit declaration.
TRANSIT_DECLARATION_PORTS = ("GBFXT", "NOOSL")


def _hours(feeder_port: str) -> int:
    try:
        return SAILING_HOURS[feeder_port]
    except KeyError:
        raise ValueError(f"{feeder_port} is not a short-sea feeder port") from None


def arrival_local(departure_local: datetime, feeder_port: str, outbound: bool = True) -> datetime:
    """Arrival in local time at the far end of a feeder sailing.

    ``outbound`` sailings leave Rotterdam for the feeder port; inbound ones
    run the other way. ``departure_local`` is in the departure port's time.
    """
    origin, destination = (HUB, feeder_port) if outbound else (feeder_port, HUB)
    departure_utc = departure_local - timedelta(hours=utc_offset(origin))
    return departure_utc + timedelta(hours=_hours(feeder_port) + utc_offset(destination))


def feeder_connection_date(mainline_arrival: date) -> date:
    """Date of the first feeder a mainline container can connect to.

    Feeders sail Monday to Friday. A container connects to the first sailing
    day after the mainline arrival date.
    """
    day = mainline_arrival + timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def transit_declaration_required(feeder_port: str) -> bool:
    """Whether cargo to or from the feeder port needs a customs transit declaration."""
    _hours(feeder_port)
    return feeder_port in TRANSIT_DECLARATION_PORTS


def days_at_sea(feeder_port: str) -> int:
    """Elapsed days at sea, rounded up to a whole day."""
    return math.ceil(_hours(feeder_port) / 24)


def schedule_line(departure_local: datetime, feeder_port: str) -> str:
    """Schedule line for an outbound feeder."""
    arrival = arrival_local(departure_local, feeder_port)
    return (
        f"Rotterdam to {get_port(feeder_port).name}: "
        f"sails {departure_local:%a %d %b %H:%M}, arrives {arrival:%a %d %b %H:%M}"
    )
