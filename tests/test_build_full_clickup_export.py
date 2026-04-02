from __future__ import annotations

import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from scripts.build_full_clickup_export import derive_export_filename, run


class BuildFullClickupExportTests(unittest.TestCase):
    def test_builds_single_full_export_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "reviewed_accounts.csv"
            output_csv = temp_path / "CLICKUP_IMPORT_FULL_FINAL.csv"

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
                    "icp_fit_score": "80",
                    "fit_class": "Keep",
                    "status_recommendation": "Researching",
                    "priority": "High",
                    "confidence": "needs_review",
                    "review_reason": "room_count_missing_size_unconfirmed",
                    "disqualifier_reason": "",
                    "Manual Confirmed": "Yes",
                    "Final Status": "Researching",
                    "Final Batch": "Batch 1",
                    "Apollo Ready": "Yes",
                    "Ownership Type": "",
                    "Independent / Chain": "Independent candidate",
                    "Direct Booking Strength": "",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "",
                    "Property Notes": "Hotel | Ružinov | Google 4.4 | 3604 reviews",
                    "Research Notes": "Strong Bratislava shortlist.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                    "source": "apify_google_places",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                export_rows = list(csv.DictReader(handle))

        self.assertEqual(len(export_rows), 1)
        self.assertEqual(export_rows[0]["Account Name"], "Apollo Hotel")
        self.assertEqual(export_rows[0]["Independent / Chain"], "Independent candidate")
        self.assertEqual(export_rows[0]["Last Reviewed Date"], "2026-04-02")
        self.assertIn("Fit class: Keep", export_rows[0]["Research Notes"])

    def test_derives_location_based_filename(self) -> None:
        rows = [
            {"country": "Slovakia", "region_city": "Bratislava"},
            {"country": "Slovakia", "region_city": "Bratislava"},
            {"country": "Slovakia", "region_city": "Ružinov"},
        ]

        filename = derive_export_filename(rows, export_date=date(2026, 4, 2))

        self.assertEqual(filename, "CLICKUP_IMPORT_FULL_SLOVAKIA_BRATISLAVA_2026-04-02.csv")

    def test_keeps_all_rows_and_sorts_best_to_worst(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "reviewed_accounts.csv"
            output_csv = temp_path / "CLICKUP_IMPORT_FULL_FINAL.csv"

            rows = [
                {
                    "account_name": "Weak Apartments",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "",
                    "hotel_type": "Apartment",
                    "room_count": "",
                    "star_rating": "",
                    "google_rating": "4.1",
                    "review_volume": "34",
                    "icp_fit_score": "18",
                    "fit_class": "Reject",
                    "status_recommendation": "Not a Fit",
                    "priority": "Low",
                    "confidence": "needs_review",
                    "review_reason": "",
                    "disqualifier_reason": "non_hotel_property_type",
                    "Manual Confirmed": "No",
                    "Final Status": "Not a Fit",
                    "Final Batch": "",
                    "Apollo Ready": "No",
                    "Ownership Type": "",
                    "Independent / Chain": "",
                    "Direct Booking Strength": "Weak",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "Low",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Missing",
                    "Main Bottleneck": "Not an ICP hotel",
                    "Property Notes": "Apartment-like property",
                    "Research Notes": "Likely outside ICP.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                    "source": "apify_google_places",
                },
                {
                    "account_name": "Review Hotel",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "https://reviewhotel.sk",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.3",
                    "review_volume": "210",
                    "icp_fit_score": "62",
                    "fit_class": "Review",
                    "status_recommendation": "Researching",
                    "priority": "Medium",
                    "confidence": "needs_review",
                    "review_reason": "room_count_missing_size_unconfirmed",
                    "disqualifier_reason": "",
                    "Manual Confirmed": "Yes",
                    "Final Status": "Researching",
                    "Final Batch": "",
                    "Apollo Ready": "No",
                    "Ownership Type": "",
                    "Independent / Chain": "Independent candidate",
                    "Direct Booking Strength": "Needs review",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "Needs review",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "Need qualification of size and business model",
                    "Property Notes": "Review candidate",
                    "Research Notes": "Needs verification.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "AI Opportunity Audit",
                    "Language": "Slovak",
                    "Urgency Indicator": "",
                    "source": "apify_google_places",
                },
                {
                    "account_name": "Best Hotel",
                    "country": "SK",
                    "region_city": "Staré Mesto",
                    "website": "https://besthotel.sk",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.7",
                    "review_volume": "1200",
                    "icp_fit_score": "88",
                    "fit_class": "Keep",
                    "status_recommendation": "Researching",
                    "priority": "High",
                    "confidence": "needs_review",
                    "review_reason": "room_count_missing_size_unconfirmed",
                    "disqualifier_reason": "",
                    "Manual Confirmed": "Yes",
                    "Final Status": "Researching",
                    "Final Batch": "",
                    "Apollo Ready": "Yes",
                    "Ownership Type": "",
                    "Independent / Chain": "Independent candidate",
                    "Direct Booking Strength": "Needs review",
                    "OTA Dependency Signal": "",
                    "Digital Maturity": "Needs review",
                    "PMS / Booking Engine Signal": "",
                    "Visible Operational Complexity": "",
                    "Website Quality": "Needs review",
                    "Main Bottleneck": "Need qualification of size and business model",
                    "Property Notes": "Strong fit",
                    "Research Notes": "Top candidate.",
                    "Last Reviewed Date": "2026-04-02",
                    "Seasonality Note": "",
                    "Commercial Complexity": "",
                    "Potential Use Case": "Guest communication and upsell automation",
                    "Language": "Slovak",
                    "Urgency Indicator": "High",
                    "source": "apify_google_places",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                export_rows = list(csv.DictReader(handle))

        self.assertEqual(len(export_rows), 3)
        self.assertEqual([row["Account Name"] for row in export_rows], ["Best Hotel", "Review Hotel", "Weak Apartments"])
        self.assertIn("Disqualifier: non hotel property type", export_rows[-1]["Research Notes"])


if __name__ == "__main__":
    unittest.main()
