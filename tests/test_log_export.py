"""Disposal log CSV export: portability, formula prefix and HTTP route, synthetic data only."""
import csv
import http.client
import io
import os
import tempfile
import threading
import unittest
from datetime import date
from http.server import ThreadingHTTPServer

from chemical_cabinet import app, db

TODAY = date(2026, 6, 1)


def retire_one(con, name="Lejía vieja (demo)", reason="=CMD('x')", method="\t-10 (demo)"):
    item_id = db.add_item(con, name, location="Armario 2 (demo)", today=TODAY)
    db.retire_item(con, item_id, reason, method, today=TODAY)
    return item_id


class RetirementsCsvTests(unittest.TestCase):
    def setUp(self):
        self.con = db.connect(":memory:")
        self.addCleanup(self.con.close)

    def rows(self, payload):
        return list(csv.reader(io.StringIO(payload.decode("utf-8-sig"), newline="")))

    def test_header_bom_and_row_contract(self):
        item_id = retire_one(self.con, name='Jabón, "Café" 🧴 (demo)', reason="Caducado (demo)",
                             method="Punto limpio,\nsegunda línea (demo)")
        payload = app.retirements_csv(db.retirement_log(self.con))
        self.assertTrue(payload.startswith(b"\xef\xbb\xbf"))
        rows = self.rows(payload)
        self.assertEqual(rows[0], ["id", "item_id", "name", "retired_on", "reason", "method"])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1], ["1", str(item_id), 'Jabón, "Café" 🧴 (demo)', "2026-06-01",
                                   "Caducado (demo)", "Punto limpio,\nsegunda línea (demo)"])

    def test_model_formula_reason_neutralised(self):
        retire_one(self.con)
        rows = self.rows(app.retirements_csv(db.retirement_log(self.con)))
        self.assertEqual(rows[1][2], "Lejía vieja (demo)")          # safe name untouched
        self.assertEqual(rows[1][4], "'" + "=CMD('x')")             # formula reason prefixed

    def test_exporter_boundaries_neutralised(self):
        # Row-shaped objects exercise exporter boundaries without model trimming.
        row = dict(id=3, item_id=2, name=" =SUM(1,1)", retired_on="2026-06-01",
                   reason="\n@SUM(1,1)", method="\t-1")
        rows = self.rows(app.retirements_csv([row]))
        for column, key in ((2, "name"), (4, "reason"), (5, "method")):
            self.assertEqual(rows[1][column], "'" + row[key])
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(rows[1]), 6)

    def test_empty_log_still_has_header(self):
        rows = self.rows(app.retirements_csv(db.retirement_log(self.con)))
        self.assertEqual(rows, [["id", "item_id", "name", "retired_on", "reason", "method"]])

    def test_newest_first_order_kept(self):
        retire_one(self.con, name="Primero (demo)", reason="r1", method="m1")
        retire_one(self.con, name="Segundo (demo)", reason="r2", method="m2")
        rows = self.rows(app.retirements_csv(db.retirement_log(self.con)))
        self.assertEqual([r[2] for r in rows[1:]], ["Segundo (demo)", "Primero (demo)"])


class LogCsvRouteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), app.make_handler(self.tmp.name, []))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.port = self.srv.server_port
        con = db.connect(os.path.join(self.tmp.name, "cabinet.sqlite3"))
        retire_one(con)
        con.close()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def req(self, path, headers):
        c = http.client.HTTPConnection("127.0.0.1", self.port)
        c.request("GET", path, headers=headers)
        r = c.getresponse()
        out = (r.status, r.read(), r.getheader("Content-Disposition"))
        c.close()
        return out

    def test_route_serves_attachment_with_rows(self):
        host = {"Host": "localhost:%d" % self.port}
        status, body, disp = self.req("/log.csv", host)
        self.assertEqual(status, 200)
        self.assertEqual(disp, "attachment; filename=chemical-cabinet-disposal-log.csv")
        rows = list(csv.reader(io.StringIO(body.decode("utf-8-sig"), newline="")))
        self.assertEqual(rows[0][3], "retired_on")
        self.assertEqual(len(rows), 2)
        status, body, _ = self.req("/log", host)
        self.assertEqual(status, 200)
        self.assertIn("href='/log.csv'", body.decode())

    def test_route_rejects_bad_host(self):
        status, _, _ = self.req("/log.csv", {"Host": "evil.example"})
        self.assertEqual(status, 403)


if __name__ == "__main__":
    unittest.main()
