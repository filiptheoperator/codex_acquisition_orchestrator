from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from agents.icp_filter import run


class IcpFilterAgentTests(unittest.TestCase):
    def test_classifies_keep_review_and_reject(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Hotel Devin",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://hoteldevin.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "88",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "1200",
                    "source": "manual_csv",
                },
                {
                    "account_name": "Residence Example",
                    "country": "Slovakia",
                    "region_city": "",
                    "website": "https://residence-example.sk",
                    "hotel_type": "apartment hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.2",
                    "review_volume": "210",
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
                    "google_rating": "4.4",
                    "review_volume": "950",
                    "source": "manual_csv",
                },
                {
                    "account_name": "District Hotel",
                    "country": "SK",
                    "region_city": "Ružinov",
                    "website": "https://districthotel.sk",
                    "hotel_type": "business hotel",
                    "room_count": "",
                    "star_rating": "4-hviezdičkový hotel",
                    "google_rating": "4.4",
                    "review_volume": "700",
                    "source": "apify_google_places",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Keep")
        self.assertEqual(result_rows[0]["status_recommendation"], "Prioritized")
        self.assertEqual(result_rows[0]["confidence"], "confirmed")
        self.assertEqual(result_rows[0]["google_rating"], "4.6")

        self.assertEqual(result_rows[1]["fit_class"], "Review")
        self.assertEqual(result_rows[1]["status_recommendation"], "Researching")
        self.assertIn("room_count_missing", result_rows[1]["review_reason"])

        self.assertEqual(result_rows[2]["fit_class"], "Reject")
        self.assertEqual(result_rows[2]["status_recommendation"], "Not a Fit")
        self.assertIn("chain_or_brand_detected", result_rows[2]["disqualifier_reason"])

        self.assertEqual(result_rows[3]["fit_class"], "Keep")
        self.assertEqual(result_rows[3]["status_recommendation"], "Researching")
        self.assertEqual(result_rows[3]["confidence"], "needs_review")
        self.assertIn("room_count_missing_size_unconfirmed", result_rows[3]["review_reason"])

    def test_downgrades_apartment_style_identity_even_when_type_says_hotel(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Best Place Apartments",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "https://bestplace.sk",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.3",
                    "review_volume": "250",
                    "raw_description": "",
                    "raw_hotel_description": "",
                    "source": "apify_google_places",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Review")
        self.assertIn("mixed_or_apartment_style_identity", result_rows[0]["review_reason"])
        self.assertNotIn("room_count_missing_size_unconfirmed", result_rows[0]["review_reason"])

    def test_rejects_known_chain_brand_from_name(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Falkensteiner Hotel Bratislava",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "https://www.falkensteiner.com",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "1000",
                    "raw_description": "",
                    "raw_hotel_description": "",
                    "source": "apify_google_places",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Reject")
        self.assertIn("chain_or_brand_detected", result_rows[0]["disqualifier_reason"])

    def test_rejects_nh_chain_variant(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Hotel NH Bratislava Gate One",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "https://www.nh-hotels.com",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "1100",
                    "raw_description": "",
                    "raw_hotel_description": "",
                    "source": "apify_google_places",
                }
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Reject")
        self.assertIn("chain_or_brand_detected", result_rows[0]["disqualifier_reason"])

    def test_adds_score_separation_between_premium_and_second_wave_keeps(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Boutique Business Hotel",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "https://boutique-business.sk",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "4",
                    "google_rating": "4.7",
                    "review_volume": "1400",
                    "raw_description": "Boutique business hotel in old town with conference rooms and wellness.",
                    "raw_hotel_description": "",
                    "source": "apify_google_places",
                },
                {
                    "account_name": "Simple Garni Stay",
                    "country": "SK",
                    "region_city": "Bratislava",
                    "website": "https://garni-stay.sk",
                    "hotel_type": "Hotel",
                    "room_count": "",
                    "star_rating": "3",
                    "google_rating": "4.1",
                    "review_volume": "90",
                    "raw_description": "Simple garni airport stay with basic rooms.",
                    "raw_hotel_description": "",
                    "source": "apify_google_places",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Keep")
        self.assertEqual(result_rows[1]["fit_class"], "Keep")
        self.assertGreater(int(result_rows[0]["icp_fit_score"]), int(result_rows[1]["icp_fit_score"]))

    def test_supports_named_kosice_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Kosice Hotel",
                    "country": "Slovakia",
                    "region_city": "Košice",
                    "website": "https://kosicehotel.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "60",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "500",
                    "source": "manual_csv",
                },
                {
                    "account_name": "Bratislava Hotel",
                    "country": "Slovakia",
                    "region_city": "Bratislava",
                    "website": "https://bratislavahotel.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "60",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "500",
                    "source": "manual_csv",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv, icp_profile="kosice")

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Keep")
        self.assertEqual(result_rows[0]["status_recommendation"], "Prioritized")
        self.assertEqual(result_rows[1]["fit_class"], "Review")
        self.assertIn("region_unclear_or_outside_priority_region", result_rows[1]["review_reason"])

    def test_supports_named_praha_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            input_csv = temp_path / "normalized_accounts.csv"
            output_csv = temp_path / "accounts_scored.csv"

            rows = [
                {
                    "account_name": "Prague Hotel",
                    "country": "Czech Republic",
                    "region_city": "Praha",
                    "website": "https://praguehotel.cz",
                    "hotel_type": "boutique hotel",
                    "room_count": "60",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "500",
                    "source": "manual_csv",
                },
                {
                    "account_name": "Kosice Hotel",
                    "country": "Slovakia",
                    "region_city": "Košice",
                    "website": "https://kosicehotel.sk",
                    "hotel_type": "boutique hotel",
                    "room_count": "60",
                    "star_rating": "4",
                    "google_rating": "4.6",
                    "review_volume": "500",
                    "source": "manual_csv",
                },
            ]

            with input_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(input_csv, output_csv, icp_profile="praha")

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                result_rows = list(csv.DictReader(handle))

        self.assertEqual(result_rows[0]["fit_class"], "Keep")
        self.assertEqual(result_rows[0]["status_recommendation"], "Prioritized")
        self.assertEqual(result_rows[1]["fit_class"], "Reject")
        self.assertIn("outside_allowed_country_scope", result_rows[1]["disqualifier_reason"])


if __name__ == "__main__":
    unittest.main()
