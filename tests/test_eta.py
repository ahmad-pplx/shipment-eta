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


def test_eastbound_dateline_crossing_keeps_full_offset_difference():
    # Regression for issue 42: Busan (+9) to Vancouver (-8) is a 17-hour shift,
    # which must not be wrapped to +7 hours. Sails 10 Jan 12:00, 11 days at sea:
    # 21 Jan 12:00 Busan = 21 Jan 03:00 UTC = 20 Jan 19:00 Vancouver.
    departure = datetime(2027, 1, 10, 12, 0)
    assert arrival_date(departure, "KRPUS", "CAVAN", 264) == date(2027, 1, 20)
