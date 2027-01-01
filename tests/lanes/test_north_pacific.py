from datetime import date, datetime

import pytest

from shipment_eta.lanes import north_pacific as np_lane


def test_ice_class_in_season_and_out():
    assert np_lane.ice_class_required(date(2027, 1, 5)) is True
    assert np_lane.ice_class_required(date(2027, 7, 6)) is False


def test_planned_passage_adds_winter_allowance():
    assert np_lane.planned_passage_hours(150, date(2027, 1, 5)) == 162.0
    assert np_lane.planned_passage_hours(150, date(2027, 7, 6)) == 150


def test_berth_window_dutch_harbor_to_anchorage():
    # Sails Tuesday 08:00, 60 hours at sea, 18 hours at anchor
    departure = datetime(2027, 1, 5, 8, 0)
    assert np_lane.berth_window_date(departure, "USDUT", "USANC", 60) == date(2027, 1, 8)


def test_calendar_days_vladivostok_to_yokohama():
    departure = datetime(2027, 1, 5, 22, 0)
    assert np_lane.calendar_days_on_schedule(departure, "RUVVO", "JPYOK", 40) == 2


def test_berth_window_yokohama_to_dutch_harbor_crossing_date_line():
    # 2027-01-05 16:00 at UTC+9 is 07:00 UTC; 162 hours later is
    # 2027-01-11 16:00 at Dutch Harbor (UTC-9).
    departure = datetime(2027, 1, 5, 16, 0)
    assert np_lane.berth_window_date(departure, "JPYOK", "USDUT", 150) == date(2027, 1, 11)


def test_calendar_days_yokohama_to_dutch_harbor_crossing_date_line():
    # Sea arrival is 2027-01-11 04:00 at Dutch Harbor, six calendar days
    # after the January 5 sailing date at Yokohama.
    departure = datetime(2027, 1, 5, 16, 0)
    assert np_lane.calendar_days_on_schedule(departure, "JPYOK", "USDUT", 150) == 6


def test_days_at_sea_rounds_up():
    assert np_lane.days_at_sea(150) == 7


def test_rejects_pair_outside_the_string():
    with pytest.raises(ValueError):
        np_lane.berth_window_date(datetime(2027, 1, 5, 8, 0), "USANC", "KRPUS", 100)
