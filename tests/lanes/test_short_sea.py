from datetime import date, datetime

import pytest

from shipment_eta.lanes import short_sea as ss


def test_outbound_arrival_felixstowe():
    assert ss.arrival_local(datetime(2027, 1, 5, 20, 0), "GBFXT") == datetime(2027, 1, 6, 6, 0)


def test_inbound_arrival_from_dublin():
    assert ss.arrival_local(datetime(2027, 1, 5, 8, 0), "IEDUB", outbound=False) == datetime(2027, 1, 6, 23, 0)


def test_feeder_connection_skips_weekend():
    assert ss.feeder_connection_date(date(2027, 1, 8)) == date(2027, 1, 11)


def test_transit_declaration_ports():
    assert ss.transit_declaration_required("GBFXT") is True
    assert ss.transit_declaration_required("DEHAM") is False


def test_schedule_line_oslo():
    line = ss.schedule_line(datetime(2027, 1, 5, 14, 0), "NOOSL")
    assert line == "Rotterdam to Oslo: sails Tue 05 Jan 14:00, arrives Thu 07 Jan 00:00"


def test_unknown_feeder_port_is_rejected():
    with pytest.raises(ValueError):
        ss.days_at_sea("USNYC")
