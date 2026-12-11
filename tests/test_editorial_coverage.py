"""Ensure the all-page editorial review covers each shipped route once."""
import json
from collections import Counter
from pathlib import Path
import unittest

from test_navigation import EXISTING_ROUTES

ROOT = Path(__file__).resolve().parents[1]


class EditorialCoverageTests(unittest.TestCase):
    def test_primary_and_secondary_reviews_cover_all_nineteen_routes_once(self):
        routes = []
        for name in ("editorial-primary-review.json", "editorial-secondary-review.json"):
            review = json.loads((ROOT / "docs" / name).read_text())
            # Historical reviews retain their original route spelling; map the
            # one retired label to the active destination when comparing coverage.
            routes.extend("/connect/" if record["route"] == "/contact/" else record["route"] for record in review["routes"])
        counts = Counter(routes)
        expected = set(EXISTING_ROUTES) | {"/404.html"}
        self.assertEqual(len(expected), 19)
        self.assertEqual(set(counts), expected)
        self.assertEqual({route: count for route, count in counts.items() if count != 1}, {})
        print(f"Editorial coverage: {len(counts)} unique routes, each reviewed exactly once")


if __name__ == "__main__":
    unittest.main(verbosity=2)
