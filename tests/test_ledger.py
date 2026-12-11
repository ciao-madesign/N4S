import base64, json, sqlite3, sys, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "box" / "ledger"), str(ROOT / "box" / "dashboard")]
import ledger, serve
from http.server import HTTPServer

EVENTS = [
 {"ts": "2026-12-01T10:00:00", "device": "tv", "host": "ad.doubleclick.net", "bytes_out": 100},
 {"ts": "2026-12-03T09:00:00", "device": "tv", "host": "x.doubleclick.net", "bytes_out": 50},
 {"ts": "2026-12-02T09:00:00", "device": "phone", "host": "api.unknown-shop.example", "bytes_out": 7},
 {"ts": "2026-12-02T09:05:00", "device": "pc", "host": "deb.debian.org", "bytes_out": 5},
]
class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.db = f"{self.tmp}/l.db"
        self.con = ledger.connect(self.db)
        self.cats = json.loads(ledger.CATS.read_text()); self.values = json.loads(ledger.VALUES.read_text())
        ledger.ingest(self.con, [json.dumps(e) for e in EVENTS], self.cats)
    def test_aggregation(self):
        r = {(x["device"], x["collector"]): x for x in ledger.report(self.con, self.cats, self.values)}
        g = r[("tv", "Google")]
        self.assertEqual((g["bytes_out"], g["hits"], g["first_seen"], g["last_seen"]), (150, 2, "2026-12-01T10:00:00", "2026-12-03T09:00:00"))
        self.assertEqual(g["kinds_basis"], "deduced")
    def test_unknown_host_unclassified_no_kinds(self):
        r = {x["collector"]: x for x in ledger.report(self.con, self.cats, self.values)}
        self.assertEqual(r["api.unknown-shop.example"]["kinds"], []); self.assertEqual(r["api.unknown-shop.example"]["values"], {})
    def test_essential_has_no_kinds(self):
        r = {x["collector"]: x for x in ledger.report(self.con, self.cats, self.values)}
        self.assertEqual(r["Debian"]["kinds"], [])
    def test_measures_not_summed(self):
        v = ledger.ranges(self.values, ["identifiers"])
        self.assertTrue(set(v) <= {"collector_value", "market_price", "asking_price"})
        self.assertIn("market_price", v); self.assertEqual(v["market_price"]["max"], 8)
    def test_no_values_stored(self):
        cols = [c[1] for t in ("devices", "collectors", "contacts") for c in self.con.execute(f"PRAGMA table_info({t})")]
        self.assertFalse({"value", "content", "payload", "url", "path"} & set(cols))
    def test_dashboard_auth_and_refuse_all(self):
        self.assertEqual(serve.main(["--db", self.db, "--bind", "0.0.0.0", "--password-file", __file__]), 2)
        H = serve.make_handler(self.db, self.values, self.cats, "pw")
        s = HTTPServer(("127.0.0.1", 0), H); port = s.server_address[1]
        threading.Thread(target=s.serve_forever, daemon=True).start()
        try:
            with self.assertRaises(urllib.error.HTTPError) as c: urllib.request.urlopen(f"http://127.0.0.1:{port}/")
            self.assertEqual(c.exception.code, 401)
            rq = urllib.request.Request(f"http://127.0.0.1:{port}/report.json", headers={"Authorization": "Basic " + base64.b64encode(b"n4s:pw").decode()})
            self.assertEqual(len(json.load(urllib.request.urlopen(rq))), 3)
        finally: s.shutdown()
if __name__ == "__main__": unittest.main()
