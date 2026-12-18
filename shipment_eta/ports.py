"""Port reference data shared by the ETA code and the lane modules.

``utc_offset`` is the port's standard-time offset from UTC in hours. Carrier
schedules are published in port standard time, so daylight saving time is not
applied anywhere in this package (see README, "Time handling").
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Port:
    code: str
    name: str
    utc_offset: float
    lat: float
    lon: float


_PORTS = (
    # Asia
    Port("CNSHA", "Shanghai", 8.0, 31.23, 121.47),
    Port("KRPUS", "Busan", 9.0, 35.10, 129.04),
    Port("JPYOK", "Yokohama", 9.0, 35.44, 139.64),
    Port("SGSIN", "Singapore", 8.0, 1.26, 103.82),
    Port("LKCMB", "Colombo", 5.5, 6.95, 79.85),
    Port("HKHKG", "Hong Kong", 8.0, 22.30, 114.17),
    Port("RUVVO", "Vladivostok", 10.0, 43.11, 131.89),
    Port("INNSA", "Nhava Sheva", 5.5, 18.95, 72.95),
    Port("AEJEA", "Jebel Ali", 4.0, 25.01, 55.06),
    # North America
    Port("USLAX", "Los Angeles", -8.0, 33.73, -118.26),
    Port("USLGB", "Long Beach", -8.0, 33.75, -118.19),
    Port("USOAK", "Oakland", -8.0, 37.80, -122.30),
    Port("CAVAN", "Vancouver", -8.0, 49.29, -123.11),
    Port("USHNL", "Honolulu", -10.0, 21.31, -157.87),
    Port("USANC", "Anchorage", -9.0, 61.24, -149.89),
    Port("USDUT", "Dutch Harbor", -9.0, 53.89, -166.54),
    Port("USCHI", "Chicago rail ramp", -6.0, 41.85, -87.65),
    Port("USNYC", "New York", -5.0, 40.68, -74.04),
    Port("USSAV", "Savannah", -5.0, 32.08, -81.09),
    Port("CAHAL", "Halifax", -4.0, 44.65, -63.57),
    # Oceania and the South Pacific
    Port("NZAKL", "Auckland", 12.0, -36.84, 174.77),
    Port("AUSYD", "Sydney", 10.0, -33.86, 151.20),
    Port("FJSUV", "Suva", 12.0, -18.13, 178.42),
    Port("WSAPW", "Apia", 13.0, -13.83, -171.76),
    Port("TOTBU", "Nuku'alofa", 13.0, -21.14, -175.20),
    Port("ASPPG", "Pago Pago", -11.0, -14.28, -170.69),
    Port("PFPPT", "Papeete", -10.0, -17.54, -149.57),
    Port("GUGUM", "Apra Harbor, Guam", 10.0, 13.44, 144.66),
    # Europe
    Port("NLRTM", "Rotterdam", 1.0, 51.95, 4.14),
    Port("DEHAM", "Hamburg", 1.0, 53.54, 9.98),
    Port("BEANR", "Antwerp", 1.0, 51.26, 4.40),
    Port("FRLEH", "Le Havre", 1.0, 49.48, 0.11),
    Port("GBFXT", "Felixstowe", 0.0, 51.96, 1.35),
    Port("IEDUB", "Dublin", 0.0, 53.35, -6.20),
    Port("NOOSL", "Oslo", 1.0, 59.90, 10.74),
    # Latin America
    Port("MXZLO", "Manzanillo", -6.0, 19.05, -104.32),
    Port("PABLB", "Balboa", -5.0, 8.95, -79.57),
    Port("PECLL", "Callao", -5.0, -12.05, -77.15),
    Port("CLVAP", "Valparaiso", -4.0, -33.03, -71.63),
)

PORTS = {port.code: port for port in _PORTS}


def get_port(code: str) -> Port:
    """Return the port for a UN/LOCODE. Raises KeyError for an unknown code."""
    try:
        return PORTS[code]
    except KeyError:
        raise KeyError(f"unknown port code: {code!r}") from None


def utc_offset(code: str) -> float:
    """Standard-time UTC offset of a port, in hours (east of Greenwich is positive)."""
    return get_port(code).utc_offset
