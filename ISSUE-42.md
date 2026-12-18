# #42 Arrival dates are off by one day for routes that cross the International Date Line

Status: open
Opened: 2026-12-14 by Dalia Renwick (customer operations)
Labels: bug, portal

The booking portal shows the wrong arrival date for shipments whose route crosses the International Date Line. Routes that stay on one side of it look right.

Example shipment:

- Booking TD-88213, MV Calder Strait
- Shanghai (CNSHA) to Los Angeles (USLAX)
- Sails 5 January 2027 at 18:00 Shanghai time, 14 days at sea (336 hours)
- Portal shows arrival on 20 January 2027
- The carrier and the Los Angeles terminal both have the vessel berthing on 19 January 2027, local time

The customer booked trucks for the 20th and paid a day of storage. We have had the same complaint on other Pacific bookings. Shanghai to Rotterdam and Rotterdam to New York bookings are showing the right date.

Triage note (engineering): reproduced by the eastbound test in tests/test_eta.py, which fails on main.
