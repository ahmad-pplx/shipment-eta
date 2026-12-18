from datetime import date

from shipment_eta.delay_report import ShipmentDelay, classify, render_delay_report, summary

SHIPMENTS = [
    ShipmentDelay("TD-88213", "MV Calder Strait", "transpacific", date(2027, 1, 12), date(2027, 1, 12)),
    ShipmentDelay("TD-88240", "MV Orrin Bay", "asia_europe", date(2027, 1, 14), date(2027, 1, 16)),
    ShipmentDelay("TD-88251", "MV Halden Reach", "oceania", date(2027, 1, 9), date(2027, 1, 14)),
]


def test_classify_boundaries():
    assert classify(0) == "on time"
    assert classify(-1) == "on time"
    assert classify(2) == "late"
    assert classify(3) == "critical"


def test_report_lists_latest_first():
    lines = render_delay_report(SHIPMENTS).splitlines()
    assert lines[0].startswith("| Booking")
    assert "TD-88251" in lines[2]
    assert "TD-88213" in lines[4]


def test_summary_counts():
    assert summary(SHIPMENTS) == {"on time": 1, "late": 1, "critical": 1}
