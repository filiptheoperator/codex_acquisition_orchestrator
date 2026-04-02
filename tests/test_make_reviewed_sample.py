from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from scripts.make_reviewed_sample import run


class MakeReviewedSampleTests(unittest.TestCase):
    def test_builds_consistent_reviewed_sample(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "review_sheet.csv"
            output_csv = temp_path / "reviewed_accounts.csv"

            rows = [
                {
                    "account_name": "Hotel Devin",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://hoteldevin.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "88",
                    "star_rating": "4",
                    "icp_fit_score": "100",
                    "fit_class": "Keep",
                    "status_recommendation": "Prioritized",
                    "priority": "High",
                    "confidence": "confirmed",
                    "review_reason": "",
                    "disqualifier_reason": "",
                    "Manual Confirmed": "",
                    "Final Status": "Prioritized",
                    "Final Batch": "Batch 1",
                    "Apollo Ready": "",
                    "Property Notes": "",
                    "Research Notes": "",
                    "source": "manual_csv",
                },
                {
                    "account_name": "Boutique Rooms Trnava",
                    "country": "Slovakia",
                    "region_city": "Trnava",
                    "website": "https://boutiqueroomstrnava.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "42",
                    "star_rating": "4",
                    "icp_fit_score": "80",
                    "fit_class": "Review",
                    "status_recommendation": "Researching",
                    "priority": "Medium",
                    "confidence": "needs_review",
                    "review_reason": "region_unclear_or_outside_priority_region",
                    "disqualifier_reason": "",
                    "Manual Confirmed": "",
                    "Final Status": "Researching",
                    "Final Batch": "Batch 2",
                    "Apollo Ready": "",
                    "Property Notes": "",
                    "Research Notes": "",
                    "source": "manual_csv",
                },
                {
                    "account_name": "Hilton City",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://hilton.example.com",
                    "hotel_type": "hotel",
                    "room_count": "150",
                    "star_rating": "5",
                    "icp_fit_score": "60",
                    "fit_class": "Reject",
                    "status_recommendation": "Not a Fit",
                    "priority": "Low",
                    "confidence": "inferred",
                    "review_reason": "",
                    "disqualifier_reason": "chain_or_brand_detected",
                    "Manual Confirmed": "",
                    "Final Status": "Not a Fit",
                    "Final Batch": "",
                    "Apollo Ready": "",
                    "Property Notes": "",
                    "Research Notes": "",
                    "source": "manual_csv",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                reviewed_rows = list(csv.DictReader(handle))

        self.assertEqual(reviewed_rows[0]["Manual Confirmed"], "Yes")
        self.assertEqual(reviewed_rows[0]["Apollo Ready"], "Yes")
        self.assertTrue(reviewed_rows[0]["Property Notes"])

        self.assertEqual(reviewed_rows[1]["Manual Confirmed"], "Yes")
        self.assertEqual(reviewed_rows[1]["Final Batch"], "")
        self.assertEqual(reviewed_rows[1]["Apollo Ready"], "No")

        self.assertEqual(reviewed_rows[2]["Manual Confirmed"], "No")
        self.assertEqual(reviewed_rows[2]["Final Status"], "Not a Fit")
