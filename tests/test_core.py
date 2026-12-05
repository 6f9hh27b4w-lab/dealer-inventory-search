import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dealer_search.normalize import normalize_listing, to_int  # noqa: E402
from dealer_search.query import Query  # noqa: E402
from dealer_search.rank import rank  # noqa: E402
from dealer_search.search import run_search  # noqa: E402
from dealer_search.stores import eligible, load_stores  # noqa: E402
from dealer_search.vin import vin_ok  # noqa: E402
from dealer_search.watch import diff, run_watch  # noqa: E402

EX = os.path.join(os.path.dirname(__file__), "..", "examples")
GOOD_VIN = "1M8GDM9AXKP042788"  # standard published check-digit example


class Core(unittest.TestCase):
    def test_to_int(self):
        self.assertEqual(to_int("$31,995"), 31995)
        self.assertEqual(to_int("42,100 mi"), 42100)
        self.assertIsNone(to_int("call"))

    def test_vin(self):
        self.assertTrue(vin_ok(GOOD_VIN))
        self.assertFalse(vin_ok("1M8GDM9AXKP042789"))
        self.assertFalse(vin_ok("short"))

    def test_normalize_aliases(self):
        r = normalize_listing({"modelYear": "2021", "brand": "Porsche", "model": "Macan", "type": "Used Vehicle",
                               "mileage": "47,800", "internetPrice": "$36,500"}, dealer="X")
        self.assertEqual((r["year"], r["miles"], r["price"], r["condition"], r["dealer"]), (2021, 47800, 36500, "used", "X"))

    def test_query(self):
        q = Query("Porsche", "Macan", max_miles=49000, max_price=40000)
        self.assertEqual(q.match({"make": "Porsche", "model": "Macan", "miles": 47800, "price": 36500})[0], True)
        self.assertEqual(q.match({"make": "Porsche", "model": "Macan", "miles": 50000, "price": 36500}), (False, "miles"))
        ok, note = q.match({"make": "Porsche", "model": "Macan", "miles": None, "price": 1})
        self.assertTrue(ok and "miles unknown" in note)

    def test_eligibility(self):
        s = {"status": "in", "tier": "local", "distance_miles": "5"}
        self.assertTrue(eligible(s, ("local",), 50)[0])
        self.assertEqual(eligible({**s, "status": "out"}), (False, "status"))
        self.assertEqual(eligible({**s, "tier": "regional"}), (False, "tier"))
        self.assertEqual(eligible({**s, "distance_miles": "99"}, ("local",), 50), (False, "distance"))

    def test_rank(self):
        rows = [{"price": 30000, "miles": 1}, {"price": 25500, "miles": 9}, {"price": 24900, "miles": 5}]
        self.assertEqual([r["price"] for r in rank(rows, 25000)], [24900, 25500, 30000])

    def test_search_example(self):
        stores = load_stores(os.path.join(EX, "stores.example.csv"))
        res, cov = run_search(stores, Query("Porsche", "Cayenne", max_miles=50000), ("local",), 50, 41000, EX)
        self.assertEqual(len(res), 1)  # same VIN listed by two stores -> deduped
        status = {c["dealer"]: c["status"] for c in cov}
        self.assertEqual(status["Broken Feed Motors"], "unread")
        self.assertNotIn("Far Away Cars", status)
        self.assertNotIn("Excluded Dealer", status)

    def test_watch(self):
        a = [{"vin": "V1", "price": 30000}, {"vin": "V2", "price": 20000}]
        b = [{"vin": "V1", "price": 29000}, {"vin": "V2", "price": 19900}, {"vin": "V3", "price": 1}]
        d = diff(a, b)
        self.assertEqual([r["vin"] for r in d["new"]], ["V3"])
        self.assertEqual([r["vin"] for r in d["price_drops"]], ["V1"])
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(len(run_watch("w", a, t)["new"]), 2)
            self.assertEqual(len(run_watch("w", a, t)["new"]), 0)


if __name__ == "__main__":
    unittest.main()
