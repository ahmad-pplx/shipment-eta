from datetime import date, datetime

import pytest

from shipment_eta.lanes import latin_america as la


def test_arrival_local_coastal_leg():
    # Valparaiso to Callao, 72 hours, Callao is one hour behind
    departure = datetime(2027, 1, 5, 12, 0)
    assert la.arrival_local(departure, "CLVAP", "PECLL", 72) == datetime(2027, 1, 8, 11, 0)


def test_arrival_local_shanghai_to_manzanillo():
    # Sails Shanghai 5 January 20:00, 420 hours at sea
    departure = datetime(2027, 1, 5, 20, 0)
    assert la.arrival_local(departure, "CNSHA", "MXZLO", 420) == datetime(2027, 1, 22, 18, 0)


def test_days_at_sea_rounds_up():
    assert la.days_at_sea(600) == 25
    assert la.days_at_sea(601) == 26


def test_shipper_notice_date_coastal_leg():
    # Berths Callao 23:30; shipper in Valparaiso is one hour ahead
    arrival = datetime(2027, 1, 8, 23, 30)
    assert la.shipper_notice_date(arrival, "PECLL", "CLVAP") == date(2027, 1, 9)


def test_shipper_notice_date_eastbound_date_line_crossing():
    # Berths Manzanillo 18:00 on 22 January; it is already 23 January in Shanghai
    arrival = datetime(2027, 1, 22, 18, 0)
    assert la.shipper_notice_date(arrival, "MXZLO", "CNSHA") == date(2027, 1, 23)


def test_cold_chain_review():
    assert la.cold_chain_review_needed(721, perishable=True)
    assert not la.cold_chain_review_needed(721, perishable=False)
    assert not la.cold_chain_review_needed(720, perishable=True)


def test_notice_rejects_unknown_shipper_port():
    with pytest.raises(ValueError):
        la.shipper_notice_date(datetime(2027, 1, 8, 9, 0), "PECLL", "NLRTM")
