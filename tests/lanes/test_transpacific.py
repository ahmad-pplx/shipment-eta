from datetime import date, datetime

import pytest

from shipment_eta.lanes import transpacific as tp


def test_isf_deadline_is_24_hours_before_loading():
    loading = datetime(2027, 1, 5, 14, 0)
    assert tp.isf_filing_deadline(loading) == datetime(2027, 1, 4, 14, 0)


def test_pickup_ready_date_hawaii_leg():
    # Honolulu to Oakland: sails Tuesday 09:00, 110 hours at sea, 36 hours dwell
    departure = datetime(2027, 1, 5, 9, 0)
    assert tp.pickup_ready_date(departure, "USHNL", "USOAK", 110) == date(2027, 1, 11)


def test_pickup_ready_date_busan_to_los_angeles_crosses_date_line():
    # Departure is 2027-01-05 03:00 UTC; 264 hours at sea plus 60 hours dwell
    # makes the container ready at 2027-01-18 07:00 in Los Angeles (UTC-8).
    departure = datetime(2027, 1, 5, 12, 0)
    assert tp.pickup_ready_date(departure, "KRPUS", "USLAX", 264) == date(2027, 1, 18)


def test_pickup_ready_date_moves_off_sunday():
    # Would be ready Sunday 10 January; gates reopen Monday
    departure = datetime(2027, 1, 5, 9, 0)
    assert tp.pickup_ready_date(departure, "USHNL", "USOAK", 82) == date(2027, 1, 11)


def test_rail_ramp_eta_in_chicago_time():
    berthed = datetime(2027, 1, 19, 6, 0)
    assert tp.rail_ramp_eta(berthed, "USLAX") == datetime(2027, 1, 26, 20, 0)


def test_demurrage_after_free_days():
    assert tp.demurrage_charge(date(2027, 1, 11), date(2027, 1, 15)) == 0.0
    assert tp.demurrage_charge(date(2027, 1, 11), date(2027, 1, 18)) == 555.0


def test_unknown_discharge_port_rejected():
    with pytest.raises(ValueError):
        tp.pickup_ready_date(datetime(2027, 1, 5, 9, 0), "CNSHA", "USNYC", 300)
