#!/usr/bin/env python3
"""Read-only local dashboard. Listens on the address you give (default 127.0.0.1).
Give the Box's home-network address, never 0.0.0.0 and never the modem side.
Password: Basic auth, read from the file given with --password-file (one line)."""
import argparse, base64, hmac, html, json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ledger"))
import ledger

def page(rows):
    e = html.escape
    out = ["<!doctype html><meta charset=utf-8><title>N4S Box</title><h1>N4S Box: who received data</h1>",
           "<p>Record only. Kinds are <b>deduced</b> from the kind of collector, not observed. "
           "Values are estimates of what data is worth to others; the three measures are never summed.</p>",
           "<table border=1 cellpadding=4><tr><th>Device<th>Collector<th>Category<th>Kinds (deduced)<th>First<th>Last<th>Bytes out<th>Value ranges</tr>"]
    for r in rows:
        v = "<br>".join(e(f"{m}: {x['min']}–{x['max']} ({','.join(x['status'])})") for m, x in r["values"].items()) or "-"
        out.append("<tr>" + "".join(f"<td>{c}" for c in [e(r["device"]), e(r["collector"]), e(r["category"]),
                    e(", ".join(r["kinds"]) or "-"), e(r["first_seen"]), e(r["last_seen"]), r["bytes_out"], v]) + "</tr>")
    out.append("</table><p>Not shown: content of traffic. Devices that do not pass through the Box.</p>")
    return "".join(out).encode()

def make_handler(db, values, cats, password):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            sent = self.headers.get("Authorization", "")
            want = "Basic " + base64.b64encode(b"n4s:" + password.encode()).decode()
            if not hmac.compare_digest(sent, want):
                self.send_response(401); self.send_header("WWW-Authenticate", 'Basic realm="N4S"'); self.end_headers(); return
            if self.path not in ("/", "/report.json"):
                self.send_response(404); self.end_headers(); return
            rows = ledger.report(ledger.connect(db), cats, values)
            body = json.dumps(rows).encode() if self.path == "/report.json" else page(rows)
            self.send_response(200)
            self.send_header("Content-Type", "application/json" if self.path == "/report.json" else "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'none'")
            self.end_headers(); self.wfile.write(body)
        def log_message(self, *a): pass
    return H

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True)
    p.add_argument("--bind", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--password-file", required=True)
    a = p.parse_args(argv)
    if a.bind in ("0.0.0.0", "::"):
        print("refused: give the home-network address, not 0.0.0.0", file=sys.stderr); return 2
    pw = Path(a.password_file).read_text().strip()
    if not pw:
        print("refused: empty password", file=sys.stderr); return 2
    values = json.loads(ledger.VALUES.read_text()); cats = json.loads(ledger.CATS.read_text())
    HTTPServer((a.bind, a.port), make_handler(a.db, values, cats, pw)).serve_forever()

if __name__ == "__main__":
    sys.exit(main())
