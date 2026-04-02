from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from orchestrator.run_demo import run


class RunDemoTests(unittest.TestCase):
    def test_runs_scoring_and_review_without_export(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"

            rows = [
                {
                    "account_name": "Keep Hotel",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://keep.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "80",
                    "star_rating": "4",
                    "source": "manual_csv",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            summary = run(input_csv, temp_path / "runs", run_name="demo-no-export")

            run_dir = Path(summary["run_dir"])
            self.assertTrue((run_dir / "normalized" / "accounts_scored.csv").exists())
            self.assertTrue((run_dir / "review" / "review_sheet.csv").exists())
            self.assertTrue((run_dir / "review" / "review_workbook.xlsx").exists())
            self.assertTrue((run_dir / "run_summary.json").exists())
            self.assertFalse(summary["export_triggered"])
            self.assertEqual(summary["fit_class_counts"]["Keep"], 1)

    def test_runs_export_only_when_reviewed_input_is_provided(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            normalized_input = temp_path / "normalized_accounts.csv"
            reviewed_input = temp_path / "reviewed_accounts.csv"

            normalized_rows = [
                {
                    "account_name": "Keep Hotel",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://keep.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "80",
                    "star_rating": "4",
                    "source": "manual_csv",
                }
            ]
            reviewed_rows = [
                {
                    "account_name": "Keep Hotel",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://keep.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "80",
                    "star_rating": "4",
                    "icp_fit_score": "100",
                    "fit_class": "Keep",
                    "status_recommendation": "Prioritized",
                    "priority": "High",
                    "property_notes": "Ready account.",
                    "research_notes": "Reviewed by human.",
                    "source": "manual_csv",
                    "google_rating": "4.6",
                    "review_volume": "500",
                    "confidence": "confirmed",
                    "Manual Confirmed": "Yes",
                    "Final Status": "Prioritized",
                    "Final Batch": "Batch 1",
                    "Apollo Ready": "Yes",
                    "Ownership Type": "Owner-managed",
                    "Independent / Chain": "Independent",
                    "Direct Booking Strength": "Moderate",
                    "OTA Dependency Signal": "High",
                    "Digital Maturity": "Medium",
                    "PMS / Booking Engine Signal": "Unknown",
                    "Visible Operational Complexity": "City operations",
                    "Website Quality": "Good",
                    "Main Bottleneck": "Direct booking weakness",
                    "Property Notes": "Ready account.",
                    "Research Notes": "Reviewed by human.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "AI Opportunity Audit",
                    "Language": "Slovak",
                    "Urgency Indicator": "Medium",
                }
            ]

            with normalized_input.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(normalized_rows[0].keys()))
                writer.writeheader()
                writer.writerows(normalized_rows)

            with reviewed_input.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(reviewed_rows[0].keys()))
                writer.writeheader()
                writer.writerows(reviewed_rows)

            summary = run(normalized_input, temp_path / "runs", reviewed_input=reviewed_input, run_name="demo-with-export")

            run_dir = Path(summary["run_dir"])
            export_path = run_dir / "exports" / "CLICKUP_IMPORT_BATCH_1_FINAL.csv"

            self.assertTrue(summary["export_triggered"])
            self.assertTrue(export_path.exists())
            self.assertEqual(summary["export_counts"]["CLICKUP_IMPORT_BATCH_1_FINAL.csv"], 1)


if __name__ == "__main__":
    unittest.main()
