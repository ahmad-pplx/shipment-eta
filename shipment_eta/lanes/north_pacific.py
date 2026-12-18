"""North Pacific lane: Korea, Japan and the Russian Far East to Alaska.

Owned by the Anchorage desk. One weekly string calls Busan, Vladivostok and
Yokohama, then Dutch Harbor and Anchorage. Spares for the Alaska service
centres move on it, and the Dutch Harbor to Anchorage leg takes local cargo.
"""

import math
from datetime import date, datetime, timedelta

from ..ports import get_port, utc_offset

LOAD_PORTS = ("KRPUS", "RUVVO", "JPYOK", "USDUT")
DISCHARGE_PORTS = ("JPYOK", "USDUT", "USANC")

# Months in which the Anchorage approach needs an ice-class vessel.
ICE_SEASON_MONTHS = (11, 12, 1, 2, 3, 4)

# Hours a vessel waits at anchor for its berth window.
BERTH_WAIT_HOURS = {"JPYOK": 6, "USDUT": 12, "USANC": 18}

# Winter weather allowance added to the published passage time, in percent.
WINTER_ALLOWANCE_PCT = 8


def _check_pair(origin: str, destination: str) -> None:
    if origin not in LOAD_PORTS:
        raise ValueError(f"{origin} is not a North Pacific load port")
    if destination not in DISCHARGE_PORTS or destination == origin:
        raise ValueError(f"{destination} is not a North Pacific discharge port for {origin}")


def ice_class_required(sailing: date) -> bool:
    """Whether a sailing into Anchorage needs an ice-class vessel.

    The ice season runs from 1 November to 30 April inclusive, by sailing date.
    """
    return sailing.month in ICE_SEASON_MONTHS


def planned_passage_hours(published_hours: float, sailing: date) -> float:
    """Passage time used for planning: the published time plus the winter allowance in the ice season."""
    if published_hours < 0:
        raise ValueError("published_hours must not be negative")
    if ice_class_required(sailing):
        return round(published_hours * (1 + WINTER_ALLOWANCE_PCT / 100), 1)
    return published_hours


def berth_window_date(
    departure_local: datetime, origin: str, destination: str, transit_hours: float
) -> date:
    """Date at the discharge port on which the vessel is alongside.

    ``departure_local`` is in load-port local time. The vessel is alongside
    once the sea passage and the port's berth wait have passed; the result is
    a calendar date at the discharge port.
    """
    _check_pair(origin, destination)
    zone = math.remainder(utc_offset(destination) - utc_offset(origin), 24)
    hours = transit_hours + BERTH_WAIT_HOURS[destination]
    return (departure_local + timedelta(hours=hours + zone)).date()


def calendar_days_on_schedule(
    departure_local: datetime, origin: str, destination: str, transit_hours: float
) -> int:
    """Calendar days printed on the customer schedule.

    Counted from the sailing date at the load port to the arrival date at the
    discharge port, each on its own port's calendar. Berth wait is not included.
    """
    _check_pair(origin, destination)
    offset = utc_offset(destination) - utc_offset(origin)
    if not -12 <= offset <= 12:
        offset -= math.copysign(24, offset)
    arrival = departure_local + timedelta(hours=transit_hours + offset)
    return (arrival.date() - departure_local.date()).days


def days_at_sea(transit_hours: float) -> int:
    """Elapsed days at sea, rounded up to a whole day."""
    return math.ceil(transit_hours / 24)


def lane_summary(origin: str, destination: str) -> str:
    """One-line label for booking confirmations."""
    _check_pair(origin, destination)
    return f"{get_port(origin).name} to {get_port(destination).name} (North Pacific)"
