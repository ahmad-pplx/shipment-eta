"""Weekly delay report for the operations review."""

from dataclasses import dataclass
from datetime import date

from tabulate import tabulate


@dataclass(frozen=True)
class ShipmentDelay:
    booking: str
    vessel: str
    lane: str
    planned_arrival: date
    revised_arrival: date

    @property
    def days_late(self) -> int:
        return (self.revised_arrival - self.planned_arrival).days


def classify(days_late: int) -> str:
    """Status used in the review: on time (0 or early), late (1-2 days), critical (3+)."""
    if days_late <= 0:
        return "on time"
    if days_late <= 2:
        return "late"
    return "critical"


def delay_rows(shipments):
    """Rows for the report, latest first, then by booking reference."""
    ordered = sorted(shipments, key=lambda s: (-s.days_late, s.booking))
    return [
        [s.booking, s.vessel, s.lane, s.planned_arrival.isoformat(),
         s.revised_arrival.isoformat(), s.days_late, classify(s.days_late)]
        for s in ordered
    ]


def render_delay_report(shipments) -> str:
    """Plain-text table of every shipment with its delay and status."""
    headers = ["Booking", "Vessel", "Lane", "Planned", "Revised", "Days late", "Status"]
    return tabulate(delay_rows(shipments), headers=headers, tablefmt="github")


def summary(shipments) -> dict:
    """Counts by status, for the header of the review deck."""
    counts = {"on time": 0, "late": 0, "critical": 0}
    for s in shipments:
        counts[classify(s.days_late)] += 1
    return counts
