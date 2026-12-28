from datetime import date, datetime

from shipment_eta.eta import arrival_date


def test_same_zone_short_haul():
    # Shanghai to Singapore, four days at sea
    departure = datetime(2027, 1, 5, 8, 0)
    assert arrival_date(departure, "CNSHA", "SGSIN", 96) == date(2027, 1, 9)


def test_asia_to_europe():
    # Shanghai to Rotterdam via Suez, 31 days at sea
    departure = datetime(2027, 1, 5, 22, 0)
    assert arrival_date(departure, "CNSHA", "NLRTM", 744) == date(2027, 2, 5)


def test_transatlantic_arrives_previous_evening_local():
    # Rotterdam to New York: 02:00 departure, nine days at sea, lands 20:00 the day before
    departure = datetime(2027, 1, 5, 2, 0)
    assert arrival_date(departure, "NLRTM", "USNYC", 216) == date(2027, 1, 13)


def test_arrival_rolls_past_midnight():
    # Singapore to Colombo: arrives 01:30 local on the 10th
    departure = datetime(2027, 1, 5, 20, 0)
    assert arrival_date(departure, "SGSIN", "LKCMB", 104) == date(2027, 1, 10)


def test_eastbound_dateline_crossing():
    # Shanghai to Los Angeles, 14 days at sea
    departure = datetime(2027, 1, 5, 18, 0)
    assert arrival_date(departure, "CNSHA", "USLAX", 336) == date(2027, 1, 19)


def test_eastbound_dateline_crossing_before_local_midnight():
    # Issue #42 regression: Yokohama (+9) to Vancouver (-8), 10 days at sea.
    # Departs 10 Jan 23:00 local = 10 Jan 14:00 UTC; arrives 20 Jan 14:00 UTC = 20 Jan 06:00 local.
    # The old +/-12 h wrap shifted +7 h instead of -17 h and gave 21 Jan.
    departure = datetime(2027, 1, 10, 23, 0)
    assert arrival_date(departure, "JPYOK", "CAVAN", 240) == date(2027, 1, 20)
