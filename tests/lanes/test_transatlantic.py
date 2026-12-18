from datetime import datetime

import pytest

from shipment_eta.lanes import transatlantic as ta


def test_great_circle_rotterdam_new_york():
    assert ta.great_circle_nm("NLRTM", "USNYC") == pytest.approx(3160, abs=25)


def test_great_circle_is_symmetric():
    assert ta.great_circle_nm("FRLEH", "CAHAL") == pytest.approx(ta.great_circle_nm("CAHAL", "FRLEH"))


def test_weather_buffer_winter_only():
    assert ta.weather_buffer_hours(datetime(2027, 1, 5, 9, 0)) == 12
    assert ta.weather_buffer_hours(datetime(2027, 6, 5, 9, 0)) == 0


def test_arrival_local_in_new_york_time():
    departure = datetime(2027, 6, 1, 12, 0)
    hours = ta.sailing_hours("NLRTM", "USNYC")
    arrival = ta.arrival_local(departure, "NLRTM", "USNYC")
    elapsed = (arrival - departure).total_seconds() / 3600
    assert elapsed == pytest.approx(hours - 6, abs=0.01)


def test_berth_window_tide_restricted():
    arrival = datetime(2027, 1, 14, 4, 0)
    assert ta.berth_window(arrival, tide_restricted=True) == (arrival, datetime(2027, 1, 14, 7, 0))
