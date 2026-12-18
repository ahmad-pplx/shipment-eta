# shipment-eta

Arrival-date and lane-rule calculations for Tesmere Devices freight.
Used by the booking portal, the customer notice service and the weekly delay report.

## Layout

| Path | What it holds |
|---|---|
| `shipment_eta/ports.py` | Port reference data: code, name, UTC offset, position |
| `shipment_eta/eta.py` | Arrival time and arrival date for a booked shipment |
| `shipment_eta/delay_report.py` | Weekly delay report (needs the packages in `requirements.txt`) |
| `shipment_eta/lanes/` | One module per shipping lane, owned by that lane's operations desk |
| `tests/` | pytest suite; `tests/lanes/` has one file per lane module |
| `backlog/` | Export of the open issues, one file per issue, labelled by lane |

## Shipping lanes

| Module | Lane | Desk |
|---|---|---|
| `lanes/transpacific.py` | Asia to North American west coast | Long Beach |
| `lanes/oceania.py` | Australia and New Zealand to North America | Auckland |
| `lanes/pacific_islands.py` | South Pacific island feeder services | Suva |
| `lanes/latin_america.py` | Asia to the west coast of Latin America | Shanghai |
| `lanes/guam_hawaii.py` | US Pacific domestic service: Oakland, Honolulu, Guam | Long Beach |
| `lanes/asia_europe.py` | Asia to North Europe | Rotterdam |
| `lanes/intra_asia.py` | Short-sea services within Asia | Shanghai |
| `lanes/transatlantic.py` | North Europe to North American east coast | Rotterdam |
| `lanes/north_pacific.py` | Korea, Japan and the Russian Far East to Alaska | Anchorage |
| `lanes/air_bridge.py` | Expedited air freight, Asia via Anchorage to Chicago | Chicago |
| `lanes/india_gulf.py` | Colombo and Nhava Sheva to Jebel Ali | Colombo |
| `lanes/short_sea.py` | North Europe feeders out of Rotterdam | Rotterdam |

## Time handling

- Every time passed in or returned is a naive `datetime` in the local time of the port named in the function's docstring.
- Carrier schedules are published in port standard time, so each port has one fixed UTC offset and daylight saving time is never applied. This is deliberate.
- An arrival date is always the calendar date at the destination port.
- Elapsed time (hours or days at sea) and calendar dates are different things. Do not derive one from the other without going through the port offsets.

## Running the tests

```
pytest tests/test_eta.py        # core ETA tests, standard library only
pip install -r requirements.txt
pytest                          # full suite
```

## Contributing

Branch from `main`, open a pull request, link the issue. CI runs the full suite on every pull request.
