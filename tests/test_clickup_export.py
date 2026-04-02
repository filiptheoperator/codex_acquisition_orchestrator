from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from agents.clickup_export import run


class ClickupExportAgentTests(unittest.TestCase):
    def test_creates_three_batch_exports_with_normalized_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "reviewed_accounts.csv"
            output_dir = temp_path / "exports"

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
                    "property_notes": "Strong independent city hotel.",
                    "research_notes": "Ready for first wave.",
                    "source": "manual_csv",
                    "google_rating": "4.6",
                    "review_volume": "1200",
                    "Confidence": "confirmed",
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
                    "Property Notes": "Strong independent city hotel.",
                    "Research Notes": "Ready for first wave.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "City demand",
                    "Commercial Complexity": "Medium",
                    "Potential Use Case": "AI Opportunity Audit",
                    "Language": "Slovak",
                    "Urgency Indicator": "Medium",
                },
                {
                    "account_name": "Residence Example",
                    "country": "Slovakia",
                    "region_city": "Bratislava Region",
                    "website": "https://residence-example.sk",
                    "hotel_type": "apartment hotel",
                    "room_count": "55",
                    "star_rating": "4",
                    "icp_fit_score": "70",
                    "fit_class": "Review",
                    "status_recommendation": "Researching",
                    "priority": "Medium",
                    "property_notes": "Borderline but commercially plausible.",
                    "review_reason": "Needs manual confirmation.",
                    "source": "manual_csv",
                    "google_rating": "4.2",
                    "review_volume": "210",
                    "owner": "",
                    "confidence": "needs_review",
                    "Manual Confirmed": "No",
                    "Final Status": "Researching",
                    "Final Batch": "Batch 2",
                    "Apollo Ready": "No",
                    "Ownership Type": "",
                    "Independent / Chain": "Independent candidate",
                    "Direct Booking Strength": "",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "",
                    "Property Notes": "Borderline but commercially plausible.",
                    "Research Notes": "Needs manual confirmation.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                },
                {
                    "account_name": "Hilton City",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://hilton.example.com",
                    "hotel_type": "hotel",
                    "room_count": "150",
                    "star_rating": "5",
                    "icp_fit_score": "40",
                    "fit_class": "Reject",
                    "status_recommendation": "Not a Fit",
                    "priority": "Low",
                    "property_notes": "Chain brand.",
                    "research_notes": "Reject.",
                    "source": "manual_csv",
                    "google_rating": "4.4",
                    "review_volume": "950",
                    "confidence": "inferred",
                    "Manual Confirmed": "No",
                    "Final Status": "Not a Fit",
                    "Final Batch": "",
                    "Apollo Ready": "No",
                    "Ownership Type": "",
                    "Independent / Chain": "Chain",
                    "Direct Booking Strength": "",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "",
                    "Property Notes": "Chain brand.",
                    "Research Notes": "Reject.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                },
                {
                    "account_name": "Penzion Example",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://penzion-example.sk",
                    "hotel_type": "penzion",
                    "room_count": "24",
                    "star_rating": "3",
                    "icp_fit_score": "65",
                    "fit_class": "Review",
                    "status_recommendation": "Researching",
                    "priority": "Medium",
                    "property_notes": "Reserve candidate.",
                    "research_notes": "Use only later.",
                    "source": "manual_csv",
                    "google_rating": "4.1",
                    "review_volume": "140",
                    "owner": "Filip",
                    "confidence": "inferred",
                    "Manual Confirmed": "Yes",
                    "Final Status": "Researching",
                    "Final Batch": "Batch 3",
                    "Apollo Ready": "No",
                    "Ownership Type": "",
                    "Independent / Chain": "Independent candidate",
                    "Direct Booking Strength": "",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "",
                    "Property Notes": "Reserve candidate.",
                    "Research Notes": "Use only later.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=sorted({key for row in rows for key in row}))
                writer.writeheader()
                writer.writerows(rows)

            written_files = run(input_csv, output_dir)

            self.assertEqual(len(written_files), 3)

            with (output_dir / "CLICKUP_IMPORT_BATCH_1_FINAL.csv").open("r", encoding="utf-8", newline="") as handle:
                batch_1 = list(csv.DictReader(handle))
            with (output_dir / "CLICKUP_IMPORT_BATCH_2_FINAL.csv").open("r", encoding="utf-8", newline="") as handle:
                batch_2 = list(csv.DictReader(handle))
            with (output_dir / "CLICKUP_IMPORT_BATCH_3_FINAL.csv").open("r", encoding="utf-8", newline="") as handle:
                batch_3 = list(csv.DictReader(handle))

        self.assertEqual(len(batch_1), 1)
        self.assertEqual(batch_1[0]["Account Name"], "Hotel Devin")
        self.assertEqual(batch_1[0]["Ownership Type"], "Owner-managed")
        self.assertEqual(batch_1[0]["Independent / Chain"], "Independent")
        self.assertEqual(batch_1[0]["Language"], "Slovak")

        self.assertEqual(len(batch_2), 1)
        self.assertEqual(batch_2[0]["Account Name"], "Residence Example")
        self.assertEqual(batch_2[0]["Owner"], "Filip")
        self.assertEqual(batch_2[0]["Research Notes"], "Needs manual confirmation.")
        self.assertEqual(batch_2[0]["Website Quality"], "Needs review")

        self.assertEqual(len(batch_3), 1)
        self.assertEqual(batch_3[0]["Account Name"], "Penzion Example")
        self.assertEqual(batch_3[0]["Urgency Indicator"], "")

    def test_raises_on_invalid_status(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "reviewed_accounts.csv"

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
                    "Manual Confirmed": "Yes",
                    "Final Status": "Broken Status",
                    "Final Batch": "Batch 1",
                    "Apollo Ready": "Yes",
                    "Ownership Type": "",
                    "Independent / Chain": "Independent",
                    "Direct Booking Strength": "",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "",
                    "Property Notes": "",
                    "Research Notes": "",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                    "source": "manual_csv",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            with self.assertRaises(ValueError):
                run(input_csv, temp_path / "exports")

    def test_raises_when_review_contract_columns_are_missing(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "reviewed_accounts.csv"

            rows = [
                {
                    "account_name": "Hotel Devin",
                    "country": "Slovakia",
                    "Final Status": "Prioritized",
                    "Final Batch": "Batch 1",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            with self.assertRaises(ValueError):
                run(input_csv, temp_path / "exports")


if __name__ == "__main__":
    unittest.main()
