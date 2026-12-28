from datetime import date, datetime

import pytest

from shipment_eta.lanes import pacific_islands as pi


def test_suva_to_apia_arrival_date():
    # Sails Suva Tuesday 16:00, 62 hours at sea, Apia is one hour ahead
    departure = datetime(2027, 1, 5, 16, 0)
    assert pi.island_arrival_date(departure, "FJSUV", "WSAPW") == date(2027, 1, 8)


def test_honolulu_to_papeete_arrival_date():
    departure = datetime(2027, 1, 5, 20, 0)
    assert pi.island_arrival_date(departure, "USHNL", "PFPPT") == date(2027, 1, 12)


def test_unserved_leg_rejected():
    with pytest.raises(ValueError):
        pi.leg_hours("FJSUV", "PFPPT")


def test_feeder_connection_needs_twelve_hours():
    mainline = datetime(2027, 1, 5, 6, 0)
    assert pi.feeder_connection_ok(mainline, datetime(2027, 1, 5, 18, 0))
    assert not pi.feeder_connection_ok(mainline, datetime(2027, 1, 5, 17, 0))


def test_barge_days_round_up():
    assert pi.barge_days(0) == 0
    assert pi.barge_days(40) == 1
    assert pi.barge_days(41) == 2


def test_rotation_legs():
    assert pi.rotation("FJSUV", ["WSAPW", "TOTBU"]) == [
        ("FJSUV", "WSAPW", 62),
        ("WSAPW", "TOTBU", 50),
    ]


def test_eastbound_dateline_apia_to_pago_pago_issue_33():
    # Apia (UTC+13) 6 Jan 08:00 is 5 Jan 19:00 UTC; 9 h later is 6 Jan 04:00 UTC,
    # which is 5 Jan 17:00 in Pago Pago (UTC-11). Fixed by the shared eta.py change.
    departure = datetime(2027, 1, 6, 8, 0)
    assert pi.island_arrival_date(departure, "WSAPW", "ASPPG") == date(2027, 1, 5)
