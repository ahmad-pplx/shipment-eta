from datetime import date, datetime

import pytest

from shipment_eta.lanes import india_gulf as ig


def test_arrival_colombo_to_jebel_ali():
    departure = datetime(2027, 1, 5, 18, 0)
    assert ig.arrival_local(departure, "LKCMB", "AEJEA") == datetime(2027, 1, 10, 14, 30)


def test_arrival_is_symmetric_on_hours():
    assert ig.sailing_hours("AEJEA", "INNSA") == ig.sailing_hours("INNSA", "AEJEA") == 60


def test_document_cutoff():
    assert ig.document_cutoff(datetime(2027, 1, 5, 18, 0)) == datetime(2027, 1, 4, 6, 0)


def test_monsoon_surcharge_in_season():
    assert ig.monsoon_surcharge(date(2027, 7, 6)) == 120.0
    assert ig.monsoon_surcharge(date(2027, 1, 5)) == 0.0


def test_schedule_line():
    line = ig.schedule_line(datetime(2027, 1, 5, 18, 0), "LKCMB", "INNSA")
    assert line == "Colombo to Nhava Sheva: sails Tue 05 Jan 18:00, arrives Thu 07 Jan 22:00"


def test_unknown_sailing_is_rejected():
    with pytest.raises(ValueError):
        ig.sailing_hours("LKCMB", "SGSIN")
