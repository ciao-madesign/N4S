#!/usr/bin/env python3
"""N4S ledger, record only. Stores kinds of data, never values.

  ledger.py init   --db FILE
  ledger.py ingest --db FILE --events FILE.jsonl      one JSON per line: ts, device, host, bytes_out
  ledger.py report --db FILE [--values FILE] [--json]
"""
import argparse, json, sqlite3, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CATS = ROOT / "data" / "collector_categories.json"
VALUES = ROOT / "data" / "values.json"

def connect(db):
    con = sqlite3.connect(db)
    con.executescript((HERE / "schema.sql").read_text())
    return con

def classify(host, cats):
    """Longest matching suffix wins. Unknown host -> (host, unclassified)."""
    host = host.lower().rstrip(".")
    best = None
    for suffix in cats["hosts"]:
        if host == suffix or host.endswith("." + suffix):
            if best is None or len(suffix) > len(best):
                best = suffix
    if best is None:
        return host, "unclassified"
    company, category = cats["hosts"][best]
    return company, category

def ingest(con, events, cats):
    n = 0
    for line in events:
        line = line.strip()
        if not line:
            continue
        e = json.loads(line)
        ts, device, host = e["ts"], e["device"], e["host"]
        b = int(e.get("bytes_out", 0))
        name, cat = classify(host, cats)
        con.execute("INSERT OR IGNORE INTO devices(label) VALUES (?)", (device,))
        con.execute("INSERT OR IGNORE INTO collectors(name, category) VALUES (?,?)", (name, cat))
        d = con.execute("SELECT id FROM devices WHERE label=?", (device,)).fetchone()[0]
        c = con.execute("SELECT id FROM collectors WHERE name=?", (name,)).fetchone()[0]
        con.execute("""INSERT INTO contacts(device_id, collector_id, first_seen, last_seen, bytes_out, hits)
                       VALUES (?,?,?,?,?,1)
                       ON CONFLICT(device_id, collector_id) DO UPDATE SET
                         first_seen=MIN(first_seen, excluded.first_seen),
                         last_seen=MAX(last_seen, excluded.last_seen),
                         bytes_out=bytes_out+excluded.bytes_out, hits=hits+1""",
                    (d, c, ts, ts, b))
        n += 1
    con.commit()
    return n

def ranges(values, kinds):
    """Per measure, min and max over the values that name any of these kinds.
    The three measures are never summed or merged."""
    out = {}
    for v in values["values"]:
        if not set(v["kinds"]) & set(kinds):
            continue
        lo, hi = v["value"].get("min"), v["value"].get("max")
        mid = v["value"].get("mid")
        pts = [x for x in (lo, mid, hi) if x is not None]
        if not pts:
            continue
        m = out.setdefault(v["measure"], {"min": min(pts), "max": max(pts), "ids": [], "status": set()})
        m["min"], m["max"] = min(m["min"], min(pts)), max(m["max"], max(pts))
        m["ids"].append(v["id"]); m["status"].add(v["status"])
    for m in out.values():
        m["status"] = sorted(m["status"])
    return out

def report(con, cats, values):
    rows = con.execute("""SELECT d.label, c.name, c.category, k.first_seen, k.last_seen, k.bytes_out, k.hits
                          FROM contacts k JOIN devices d ON d.id=k.device_id
                          JOIN collectors c ON c.id=k.collector_id
                          ORDER BY d.label, k.bytes_out DESC""").fetchall()
    res = []
    for d, c, cat, f, l, b, h in rows:
        kinds = cats["categories"].get(cat, [])
        res.append({"device": d, "collector": c, "category": cat, "kinds": kinds,
                    "kinds_basis": "deduced", "first_seen": f, "last_seen": l,
                    "bytes_out": b, "hits": h, "values": ranges(values, kinds)})
    return res

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("cmd", choices=["init", "ingest", "report"])
    p.add_argument("--db", required=True)
    p.add_argument("--events")
    p.add_argument("--values", default=str(VALUES))
    p.add_argument("--categories", default=str(CATS))
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    con = connect(a.db)
    cats = json.loads(Path(a.categories).read_text())
    if a.cmd == "init":
        print("ok: ledger ready"); return 0
    if a.cmd == "ingest":
        if not a.events:
            print("give --events", file=sys.stderr); return 2
        with open(a.events) as f:
            print(f"ok: {ingest(con, f, cats)} events"); return 0
    res = report(con, cats, json.loads(Path(a.values).read_text()))
    if a.json:
        print(json.dumps(res, indent=1)); return 0
    for r in res:
        v = "; ".join(f"{m} {x['min']}-{x['max']}" for m, x in r["values"].items()) or "no value for these kinds"
        print(f"{r['device']:12} {r['collector']:14} {r['category']:13} kinds(deduced): {','.join(r['kinds']) or '-'} | {v}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
