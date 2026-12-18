from datetime import date, datetime

import pytest

from shipment_eta.lanes import guam_hawaii as gh


def test_oakland_to_honolulu_arrival():
    departure = datetime(2027, 1, 5, 17, 0)
    assert gh.arrival_local(departure, "USOAK", "USHNL") == datetime(2027, 1, 10, 5, 0)


def test_guam_to_honolulu_arrival_date():
    # Sails Guam Wednesday 6 January 09:00, 190 hours at sea
    departure = datetime(2027, 1, 6, 9, 0)
    assert gh.arrival_local(departure, "GUGUM", "USHNL") == datetime(2027, 1, 13, 11, 0)
    assert gh.arrival_date(departure, "GUGUM", "USHNL") == date(2027, 1, 13)


def test_days_at_sea_rounds_up():
    assert gh.days_at_sea("USHNL", "GUGUM") == 8
    assert gh.days_at_sea("USOAK", "USHNL") == 5


def test_military_cutoff_four_days_before_sailing():
    assert gh.military_cargo_cutoff(datetime(2027, 1, 9, 6, 0)) == datetime(2027, 1, 5, 6, 0)


def test_rotation_hours():
    assert gh.rotation_hours(["USOAK", "USHNL", "GUGUM", "USHNL", "USOAK"]) == 696


def test_unsailed_leg_rejected():
    with pytest.raises(ValueError):
        gh.leg_hours("USOAK", "GUGUM")
