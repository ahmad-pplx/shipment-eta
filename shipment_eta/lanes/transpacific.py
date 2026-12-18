"""Transpacific lane: Asia load ports to the North American west coast.

Owned by the Long Beach desk. Covers the mainline strings from Shanghai, Busan
and Yokohama and the Honolulu to Oakland leg that the same vessels call on the
way in.
"""

from datetime import date, datetime, timedelta

from ..ports import get_port, utc_offset

LOAD_PORTS = ("CNSHA", "KRPUS", "JPYOK", "USHNL")
DISCHARGE_PORTS = ("USLAX", "USLGB", "USOAK", "CAVAN")

# US Importer Security Filing: on file at least this long before loading.
ISF_LEAD_HOURS = 24

# Hours between berthing and the container being released at the gate.
TERMINAL_DWELL_HOURS = {"USLAX": 60, "USLGB": 54, "USOAK": 36, "CAVAN": 48}

# Hours on rail from the discharge terminal to the Chicago ramp.
RAIL_TRANSIT_HOURS = {"USLAX": 120, "USLGB": 120, "USOAK": 132, "CAVAN": 156}

FREE_DAYS_AT_TERMINAL = 4
DEMURRAGE_USD_PER_DAY = 185.0


def _check_pair(origin: str, destination: str) -> None:
    if origin not in LOAD_PORTS:
        raise ValueError(f"{origin} is not a transpacific load port")
    if destination not in DISCHARGE_PORTS:
        raise ValueError(f"{destination} is not a transpacific discharge port")


def isf_filing_deadline(vessel_loading_local: datetime) -> datetime:
    """Latest time the Importer Security Filing can be lodged.

    Returned in load-port local time. The filing has to be on record 24 hours
    before the vessel starts loading, so the deadline is normally the calendar
    day before the loading date.
    """
    return vessel_loading_local - timedelta(hours=ISF_LEAD_HOURS)


def pickup_ready_date(
    departure_local: datetime, origin: str, destination: str, transit_hours: float
) -> date:
    """Date at the discharge terminal on which the container can be collected.

    ``departure_local`` is in load-port local time; the result is a calendar
    date at the discharge port. The container is ready once the vessel has
    berthed and the terminal dwell has passed. Gates are closed on Sundays, so
    a Sunday result moves to the Monday.
    """
    _check_pair(origin, destination)
    hours = transit_hours + TERMINAL_DWELL_HOURS[destination]
    shift = ((utc_offset(destination) - utc_offset(origin) + 12) % 24) - 12
    ready = departure_local + timedelta(hours=hours + shift)
    if ready.weekday() == 6:
        ready += timedelta(days=1)
    return ready.date()


def rail_ramp_eta(discharge_local: datetime, discharge_port: str) -> datetime:
    """Arrival at the Chicago rail ramp, in Chicago local time.

    ``discharge_local`` is the berthing time in discharge-port local time.
    """
    if discharge_port not in DISCHARGE_PORTS:
        raise ValueError(f"{discharge_port} is not a transpacific discharge port")
    hours = TERMINAL_DWELL_HOURS[discharge_port] + RAIL_TRANSIT_HOURS[discharge_port]
    to_chicago = utc_offset("USCHI") - utc_offset(discharge_port)
    return discharge_local + timedelta(hours=hours + to_chicago)


def demurrage_charge(ready: date, collected: date) -> float:
    """Demurrage in USD for a container collected after its free days.

    The ready date is day 0. The first ``FREE_DAYS_AT_TERMINAL`` days after it
    are free; every later day is charged.
    """
    if collected < ready:
        raise ValueError("container cannot be collected before it is ready")
    chargeable = (collected - ready).days - FREE_DAYS_AT_TERMINAL
    return max(chargeable, 0) * DEMURRAGE_USD_PER_DAY


def lane_summary(origin: str, destination: str) -> str:
    """One-line label for booking confirmations."""
    _check_pair(origin, destination)
    return f"{get_port(origin).name} to {get_port(destination).name} (transpacific)"
