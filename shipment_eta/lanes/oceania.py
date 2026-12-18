"""Oceania lane: Australia and New Zealand to North America.

Owned by the Auckland desk. Bookings are taken in Auckland and Sydney; cargo
discharges at Long Beach, Oakland and Honolulu, with a return leg into Sydney.
"""

from datetime import date, datetime, timedelta

from ..ports import utc_offset

BOOKING_OFFICES = ("NZAKL", "AUSYD")
DISCHARGE_PORTS = ("USLGB", "USOAK", "USHNL", "AUSYD")

DRY_CUTOFF_HOURS = 48
REEFER_CUTOFF_HOURS = 72

# Origins whose timber packaging needs fumigation paperwork on import into
# New Zealand, which adds a working day before inspection.
FUMIGATION_ORIGINS = ("USLGB", "USOAK")


def cargo_cutoff(departure_local: datetime, reefer: bool = False) -> datetime:
    """Latest gate-in time for a sailing, in load-port local time."""
    hours = REEFER_CUTOFF_HOURS if reefer else DRY_CUTOFF_HOURS
    return departure_local - timedelta(hours=hours)


def _next_working_day(day: date) -> date:
    day += timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def biosecurity_inspection_date(arrival: date, origin: str) -> date:
    """Date of the MPI biosecurity inspection for cargo landing in New Zealand.

    The inspection is on the first working day (Monday to Friday) after the
    arrival date. Cargo from an origin in ``FUMIGATION_ORIGINS`` is inspected
    one working day later. Public holidays are not modelled.
    """
    inspection = _next_working_day(arrival)
    if origin in FUMIGATION_ORIGINS:
        inspection = _next_working_day(inspection)
    return inspection


def _hours_ahead(port: str, reference: str) -> float:
    gap = utc_offset(port) - utc_offset(reference)
    if abs(gap) > 12:
        gap = gap - 24 if gap > 0 else gap + 24
    return gap


def arrival_notice_time(
    arrival_local: datetime, discharge_port: str, office: str
) -> datetime:
    """The vessel's arrival restated in the booking office's local time.

    ``arrival_local`` is in discharge-port local time. Customer notices are
    sent by the booking office, so they quote the office's clock and calendar
    date.
    """
    if office not in BOOKING_OFFICES:
        raise ValueError(f"{office} is not an Oceania booking office")
    if discharge_port not in DISCHARGE_PORTS:
        raise ValueError(f"{discharge_port} is not an Oceania discharge port")
    return arrival_local + timedelta(hours=_hours_ahead(office, discharge_port))


def notice_due_date(arrival_local: datetime, discharge_port: str, office: str) -> date:
    """Office-local date by which the arrival notice has to go out.

    Notices are due the day after arrival, on the office's calendar.
    """
    restated = arrival_notice_time(arrival_local, discharge_port, office)
    return restated.date() + timedelta(days=1)


def reefer_plug_hours(departure_local: datetime, gate_in_local: datetime) -> float:
    """Hours a reefer sits on terminal power before sailing (same port, same clock)."""
    if gate_in_local > departure_local:
        raise ValueError("gate-in is after departure")
    return (departure_local - gate_in_local).total_seconds() / 3600
