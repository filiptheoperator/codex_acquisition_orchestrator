from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from agents.research_notes import run


class ResearchNotesAgentTests(unittest.TestCase):
    def test_derives_notes_and_business_hints_from_raw_descriptions(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "accounts_scored.csv"
            output_csv = temp_path / "accounts_enriched.csv"

            rows = [
                {
                    "account_name": "Apollo Hotel",
                    "country": "SK",
                    "region_city": "Ružinov",
                    "website": "http://www.apollohotel.sk/",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4-hviezdičkový hotel",
                    "google_rating": "4.4",
                    "review_volume": "3604",
                    "raw_description": "Svetlé izby v modernom hoteli so štýlovým barom a fitness centrom.",
                    "raw_hotel_description": "Tento moderný hotel sa nachádza v štvrti plnej obchodov. Ponúka bar a bezplatné Wi‑Fi.",
                    "source": "apify_google_places",
                    "fit_class": "Keep",
                    "status_recommendation": "Researching",
                    "confidence": "needs_review",
                    "priority": "High",
                    "icp_fit_score": "80",
                    "disqualifier_reason": "",
                    "review_reason": "room_count_missing_size_unconfirmed",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(len(result_rows), 1)
        self.assertTrue(result_rows[0]["Property Notes"])
        self.assertTrue(result_rows[0]["Research Notes"])
        self.assertEqual(result_rows[0]["Independent / Chain"], "Independent candidate")
        self.assertEqual(result_rows[0]["Ownership Type"], "")
        self.assertEqual(result_rows[0]["Direct Booking Strength"], "Needs review")
        self.assertEqual(result_rows[0]["Potential Use Case"], "AI Opportunity Audit")
        self.assertEqual(result_rows[0]["Website Quality"], "Needs review")
        self.assertEqual(result_rows[0]["Urgency Indicator"], "High")
