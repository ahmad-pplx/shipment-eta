from datetime import datetime

import pytest

from shipment_eta.lanes import intra_asia as ia


def test_transit_hours_both_directions():
    assert ia.transit_hours("CNSHA", "KRPUS") == 30
    assert ia.transit_hours("KRPUS", "CNSHA") == 30


def test_no_direct_service_rejected():
    with pytest.raises(ValueError):
        ia.transit_hours("JPYOK", "LKCMB")


def test_arrival_local_shanghai_to_busan():
    # Busan is one hour ahead of Shanghai
    departure = datetime(2027, 1, 5, 21, 0)
    assert ia.arrival_local(departure, "CNSHA", "KRPUS") == datetime(2027, 1, 7, 4, 0)


def test_typhoon_buffer_applies_in_season():
    departure = datetime(2027, 8, 3, 21, 0)
    assert ia.arrival_local(departure, "CNSHA", "KRPUS") == datetime(2027, 8, 5, 22, 0)
    assert ia.typhoon_buffer_hours(departure, "LKCMB") == 0


def test_transshipment_needs_eight_hours():
    arrival = datetime(2027, 1, 9, 6, 0)
    assert ia.transshipment_ok(arrival, datetime(2027, 1, 9, 14, 0), "SGSIN")
    assert not ia.transshipment_ok(arrival, datetime(2027, 1, 9, 13, 59), "SGSIN")


def test_latest_feeder_departure_from_shanghai():
    onward = datetime(2027, 1, 12, 18, 0)
    assert ia.latest_feeder_departure(onward, "CNSHA", "SGSIN") == datetime(2027, 1, 8, 10, 0)
