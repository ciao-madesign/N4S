# Step 2: ledger, record only

*Status 11 Dec 2026: ledger, report and local dashboard written and tested with sample events; **no real traffic capture yet**.*

## What is here

- `box/ledger/schema.sql`, `ledger.py`: SQLite ledger (devices, collectors, one row per device + collector with first/last time, bytes, hits). `init`, `ingest`, `report`.
- `data/collector_categories.json`: seed list host → company + category; category → deduced kinds (status: assumption, to replace with a licensed list).
- `data/values.json`: copy of the Klin value table (`extensions/n4s/data/values.json`). **Never edit here**: update it from Klin.
- `box/dashboard/serve.py`: read-only page, password (Basic), refuses `0.0.0.0`, no external resources.
- `tests/test_ledger.py`: `python3 -I tests/test_ledger.py`.

## Rules kept

- Only kinds of data are stored, never values, URLs or content.
- Kinds are marked **deduced**; unknown hosts are `unclassified` with no kinds and no value.
- Value ranges are shown per measure (collector value, market price, asking price), never summed; each shows the statuses of its sources.
- The ledger is local; nothing leaves the house.

## Input format (what step 2b must produce)

One JSON per line: `{"ts": ISO time, "device": label, "host": name seen, "bytes_out": n}`. Host names come from DNS answers and TLS server names (not available with ECH: those go to `unclassified`).

## Still to do

1. **Capture (2b):** a small reader on the bridge that writes the events above (DNS and TLS names, bytes per device). Needs the bench of step 1.
2. Device names (the user renames "192.168.1.23" to "Living-room TV").
3. Monthly summary; per-device and per-company views.
4. Licensed collector list; ledger format agreed with the Klin extension (step 5).
5. Dashboard behind the Box's home-side address only, started by the system service (not yet written).
