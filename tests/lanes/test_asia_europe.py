from datetime import date, datetime

import pytest

from shipment_eta.lanes import asia_europe as ae


def test_transit_hours_suez_and_cape():
    assert ae.transit_hours("SGSIN", "NLRTM") == 552
    assert ae.transit_hours("SGSIN", "NLRTM", via="cape") == 816


def test_unknown_pair_rejected():
    with pytest.raises(ValueError):
        ae.transit_hours("NLRTM", "SGSIN")


def test_arrival_local_shanghai_to_rotterdam():
    departure = datetime(2027, 1, 5, 22, 0)
    assert ae.arrival_local(departure, "CNSHA", "NLRTM") == datetime(2027, 2, 5, 15, 0)


def test_eta_window():
    arrival = datetime(2027, 2, 5, 15, 0)
    assert ae.eta_window(arrival) == (datetime(2027, 2, 5, 3, 0), datetime(2027, 2, 6, 3, 0))


def test_storage_days_after_free_time():
    assert ae.storage_days(date(2027, 2, 4), date(2027, 2, 9)) == 0
    assert ae.storage_days(date(2027, 2, 4), date(2027, 2, 12)) == 3
