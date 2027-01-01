from datetime import date, datetime

import pytest

from shipment_eta.lanes import oceania as oc


def test_cargo_cutoff_dry_and_reefer():
    departure = datetime(2027, 1, 8, 18, 0)
    assert oc.cargo_cutoff(departure) == datetime(2027, 1, 6, 18, 0)
    assert oc.cargo_cutoff(departure, reefer=True) == datetime(2027, 1, 5, 18, 0)


def test_inspection_next_working_day():
    # Arrives Friday 8 January, inspected Monday 11 January
    assert oc.biosecurity_inspection_date(date(2027, 1, 8), "AUSYD") == date(2027, 1, 11)


def test_inspection_extra_day_for_fumigation_origin():
    assert oc.biosecurity_inspection_date(date(2027, 1, 5), "USLGB") == date(2027, 1, 7)


def test_arrival_notice_sydney_in_auckland_time():
    arrival = datetime(2027, 1, 12, 23, 30)
    assert oc.arrival_notice_time(arrival, "AUSYD", "NZAKL") == datetime(2027, 1, 13, 1, 30)


def test_notice_due_day_after_arrival_on_office_calendar():
    arrival = datetime(2027, 1, 12, 23, 30)
    assert oc.notice_due_date(arrival, "AUSYD", "NZAKL") == date(2027, 1, 14)


def test_notice_rejects_unknown_office():
    with pytest.raises(ValueError):
        oc.arrival_notice_time(datetime(2027, 1, 12, 8, 0), "USLGB", "FJSUV")


def test_eastbound_dateline_notice_uses_office_calendar():
    # 12 Jan 08:00 at Long Beach (-8) is 12 Jan 16:00 UTC, or 13 Jan 04:00
    # at Auckland (+12). The notice is due the following office-local day.
    arrival = datetime(2027, 1, 12, 8, 0)
    assert oc.arrival_notice_time(arrival, "USLGB", "NZAKL") == datetime(2027, 1, 13, 4, 0)
    assert oc.notice_due_date(arrival, "USLGB", "NZAKL") == date(2027, 1, 14)
