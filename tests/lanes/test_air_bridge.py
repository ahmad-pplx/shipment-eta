from datetime import date, datetime

import pytest

from shipment_eta.lanes import air_bridge as ab


def test_flight_arrival_shanghai_to_anchorage():
    departure = datetime(2027, 1, 5, 21, 0)
    assert ab.flight_arrival_local(departure, "CNSHA", "USANC") == datetime(2027, 1, 5, 13, 30)


def test_flight_arrival_anchorage_to_chicago():
    departure = datetime(2027, 1, 5, 16, 0)
    assert ab.flight_arrival_local(departure, "USANC", "USCHI") == datetime(2027, 1, 6, 0, 30)


def test_delivery_promise_anchorage_to_chicago():
    # Tendered 06:00 Anchorage time, available 00:30 next day in Chicago
    assert ab.delivery_promise_date(datetime(2027, 1, 5, 6, 0), "USANC", "USCHI") == date(2027, 1, 6)


def test_delivery_promise_shanghai_to_chicago_crosses_date_line_eastbound():
    # 02:00 UTC on 5 January plus 27 hours is 05:00 UTC on 6 January,
    # or 23:00 Chicago time on 5 January; the after-cutoff promise is 6 January.
    assert ab.delivery_promise_date(datetime(2027, 1, 5, 10, 0), "CNSHA", "USCHI") == date(2027, 1, 6)


def test_delivery_promise_rolls_after_cutoff():
    # Tendered 20:00 Anchorage time, available 14:30 next day; one hour later rolls a day
    assert ab.delivery_promise_date(datetime(2027, 1, 5, 20, 0), "USANC", "USCHI") == date(2027, 1, 6)
    assert ab.delivery_promise_date(datetime(2027, 1, 5, 21, 0), "USANC", "USCHI") == date(2027, 1, 7)


def test_chargeable_weight_uses_volume_when_greater():
    assert ab.chargeable_weight_kg(40, 120, 80, 60) == 96.0
    assert ab.chargeable_weight_kg(120.2, 120, 80, 60) == 120.5


def test_customs_release_same_day_and_next_working_day():
    assert ab.customs_release_time(datetime(2027, 1, 5, 13, 30)) == datetime(2027, 1, 5, 17, 0)
    assert ab.customs_release_time(datetime(2027, 1, 8, 16, 0)) == datetime(2027, 1, 11, 9, 0)


def test_unknown_sector_is_rejected():
    with pytest.raises(ValueError):
        ab.block_hours("USCHI", "CNSHA")
