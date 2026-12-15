# Cargo night network: flight data extract

Data behind the Airspace Atlas video "You'll Never See These Planes Take Off".

Contains information from [adsb.lol](https://github.com/adsblol/globe_history_2026) (daily release for 2026-12-09 UTC), made available here under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

- `tracks.json`: simplified tracks of cargo airlines. `[op, [seconds, lon*1000, lat*1000, ...]]`; op 0 = FedEx, 1 = UPS, 2 = other.
- `dots.json`: airliner and cargo plane positions every 10 minutes, North America and central Europe.
- `feeders.json`: Cessna Caravan flights of airlines known to fly for FedEx.
- `filter_cargo.py`, `snapshots.py`, `build_tracks.py`, `build_dots.py`: the scripts that made them.
