from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from agents.review_prep import run


class ReviewPrepAgentTests(unittest.TestCase):
    def test_creates_sorted_review_csv_and_workbook(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "accounts_scored.csv"
            csv_output = temp_path / "review_sheet.csv"
            workbook_output = temp_path / "review_workbook.xlsx"

            rows = [
                {
                    "account_name": "Reject Hotel",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://reject.sk",
                    "hotel_type": "hotel",
                    "room_count": "150",
                    "star_rating": "5",
                    "google_rating": "4.4",
                    "review_volume": "950",
                    "source": "manual_csv",
                    "fit_class": "Reject",
                    "status_recommendation": "Not a Fit",
                    "confidence": "inferred",
                    "priority": "Low",
                    "icp_fit_score": "40",
                    "disqualifier_reason": "room_count_outside_demo_band",
                    "review_reason": "",
                },
                {
                    "account_name": "Review Hotel",
                    "country": "Slovakia",
                    "region_city": "",
                    "website": "https://review.sk",
                    "hotel_type": "apartment hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.2",
                    "review_volume": "210",
                    "source": "manual_csv",
                    "fit_class": "Review",
                    "status_recommendation": "Researching",
                    "confidence": "needs_review",
                    "priority": "Medium",
                    "icp_fit_score": "70",
                    "disqualifier_reason": "",
                    "review_reason": "room_count_missing",
                },
                {
                    "account_name": "Keep Hotel",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://keep.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "80",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "1200",
                    "source": "manual_csv",
                    "fit_class": "Keep",
                    "status_recommendation": "Prioritized",
                    "confidence": "confirmed",
                    "priority": "High",
                    "icp_fit_score": "100",
                    "disqualifier_reason": "",
                    "review_reason": "",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, csv_output, workbook_output)

            with csv_output.open("r", encoding="utf-8", newline="") as handle:
                review_rows = list(csv.DictReader(handle))

            workbook = load_workbook(workbook_output)
            sheet = workbook["Review"]

        self.assertEqual(review_rows[0]["account_name"], "Keep Hotel")
        self.assertEqual(review_rows[1]["account_name"], "Review Hotel")
        self.assertEqual(review_rows[2]["account_name"], "Reject Hotel")

        self.assertEqual(review_rows[0]["Final Status"], "Prioritized")
        self.assertEqual(review_rows[0]["Final Batch"], "Batch 1")
        self.assertEqual(review_rows[0]["Apollo Ready"], "Yes")
        self.assertEqual(review_rows[0]["google_rating"], "4.6")
        self.assertEqual(review_rows[0]["Independent / Chain"], "Independent candidate")
        self.assertEqual(review_rows[0]["Website Quality"], "Needs review")
        self.assertEqual(review_rows[0]["Language"], "Slovak")
        self.assertTrue(review_rows[0]["Last Reviewed Date"])

        self.assertEqual(review_rows[1]["Final Status"], "Researching")
        self.assertEqual(review_rows[1]["Final Batch"], "Batch 2")
        self.assertEqual(review_rows[1]["Research Notes"], "room_count_missing")

        self.assertEqual(review_rows[2]["Final Status"], "Not a Fit")
        self.assertEqual(review_rows[2]["Final Batch"], "")
        self.assertEqual(review_rows[2]["Apollo Ready"], "No")

        self.assertEqual(sheet["A2"].value, "Keep Hotel")
        header_row = [sheet.cell(row=1, column=col).value for col in range(1, sheet.max_column + 1)]
        final_status_col = header_row.index("Final Status") + 1
        self.assertEqual(sheet.cell(row=2, column=final_status_col).value, "Prioritized")
        self.assertEqual(sheet.freeze_panes, "A2")


if __name__ == "__main__":
    unittest.main()
