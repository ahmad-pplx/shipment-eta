from datetime import date, datetime

from shipment_eta.eta import arrival_date, arrival_datetime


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


def test_eastbound_dateline_crossing_offsets_more_than_12h_apart():
    # Regression for #42: Yokohama (+9) to Vancouver (-8) is a 17 h clock shift;
    # wrapping it to +7 h put the arrival a day late. 12 days at sea.
    departure = datetime(2027, 1, 5, 20, 0)
    assert arrival_datetime(departure, "JPYOK", "CAVAN", 288) == datetime(2027, 1, 17, 3, 0)
