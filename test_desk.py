import unittest
from datetime import date
from decimal import Decimal

from app import render
from model import compare, read_events, review


class DeskTests(unittest.TestCase):
    def test_future_documents_are_absent_from_html(self):
        html = render("date=2024-10-31")
        self.assertIn("3.75–4.50%", html)
        self.assertNotIn("4.2%", html)
        for event in read_events()[3:]:
            self.assertNotIn(event["source"], html)

    def test_all_revisions(self):
        for cutoff, expected in [
            ("2024-04-30", "Above"), ("2024-07-31", "Above"),
            ("2024-10-31", "Within"), ("2025-01-31", "Below")
        ]:
            with self.subTest(cutoff=cutoff):
                result = review(reversed(read_events()), date.fromisoformat(cutoff), date(2025,4,17))
                self.assertEqual(result["verdict"], expected)

    def test_gap(self):
        self.assertIn("0.3 percentage points", render("mode=review&date=2025-01-31"))

    def test_outcome_not_released(self):
        html = render("mode=review&end=2025-04-16")
        self.assertIn("Outcome unavailable", html)
        self.assertNotIn("4.2%", html)

    def test_no_target(self):
        self.assertIn("No forecast on file",render("mode=review&date=2024-04-17"))

    def test_boundary(self):
        for value in ("3.75","4.50"):
            self.assertEqual(compare(Decimal(value),Decimal("3.75"),Decimal("4.50"))[0],"Within")

    def test_invalid_dates(self):
        for query in ("date=invalid", "mode=review&end=2023-12-31"):
            with self.assertRaises(ValueError):
                render(query)

    def test_cutoff_includes_release_day(self):
        self.assertIn("3.75–4.50%",render("date=2024-10-17"))
        self.assertNotIn("3.75–4.50%",render("date=2024-10-16"))
