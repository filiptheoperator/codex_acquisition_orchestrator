from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from agents.source_ingest import run


class SourceIngestAgentTests(unittest.TestCase):
    def test_normalizes_csv_and_writes_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            raw_csv = temp_path / "raw_hotels.csv"
            output_csv = temp_path / "normalized_accounts.csv"
            metadata_json = temp_path / "run_metadata.json"

            rows = [
                {
                    "Hotel Name": "Hotel Devin",
                    "Country": "Slovakia",
                    "City": "Bratislava",
                    "Website": "https://hoteldevin.sk",
                    "Property Type": "boutique hotel",
                    "Rooms": "88",
                    "Stars": "4",
                },
                {
                    "Hotel Name": "Hotel Devin",
                    "Country": "Slovakia",
                    "City": "Bratislava",
                    "Website": "https://hoteldevin.sk",
                    "Property Type": "boutique hotel",
                    "Rooms": "88",
                    "Stars": "4",
                },
            ]

            with raw_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(raw_csv, output_csv, metadata_json, source_label="apify_csv")

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                normalized_rows = list(csv.DictReader(handle))
            with metadata_json.open("r", encoding="utf-8") as handle:
                metadata = json.load(handle)

        self.assertEqual(len(normalized_rows), 2)
        self.assertEqual(normalized_rows[0]["account_name"], "Hotel Devin")
        self.assertEqual(normalized_rows[0]["region_city"], "Bratislava")
        self.assertEqual(normalized_rows[0]["source"], "apify_csv")
        self.assertEqual(normalized_rows[0]["google_rating"], "")
        self.assertEqual(normalized_rows[0]["review_volume"], "")
        self.assertEqual(normalized_rows[0]["raw_description"], "")
        self.assertEqual(normalized_rows[0]["raw_hotel_description"], "")
        self.assertEqual(metadata["row_count_in"], 2)
        self.assertEqual(metadata["row_count_out"], 2)
        self.assertEqual(metadata["dedupe_enabled"], False)

    def test_dedupe_is_available_as_opt_in(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            raw_csv = temp_path / "raw_hotels.csv"
            output_csv = temp_path / "normalized_accounts.csv"
            metadata_json = temp_path / "run_metadata.json"

            rows = [
                {
                    "Hotel Name": "Hotel Devin",
                    "Country": "Slovakia",
                    "City": "Bratislava",
                    "Website": "https://hoteldevin.sk",
                    "Property Type": "boutique hotel",
                    "Rooms": "88",
                    "Stars": "4",
                },
                {
                    "Hotel Name": "Hotel Devin",
                    "Country": "Slovakia",
                    "City": "Bratislava",
                    "Website": "https://hoteldevin.sk",
                    "Property Type": "boutique hotel",
                    "Rooms": "88",
                    "Stars": "4",
                },
            ]

            with raw_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(raw_csv, output_csv, metadata_json, source_label="apify_csv", dedupe=True)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                normalized_rows = list(csv.DictReader(handle))
            with metadata_json.open("r", encoding="utf-8") as handle:
                metadata = json.load(handle)

        self.assertEqual(len(normalized_rows), 1)
        self.assertEqual(metadata["row_count_out"], 1)
        self.assertEqual(metadata["dedupe_enabled"], True)

    def test_normalizes_json_records(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            raw_json = temp_path / "raw_hotels.json"
            output_csv = temp_path / "normalized_accounts.csv"
            metadata_json = temp_path / "run_metadata.json"

            payload = {
                "items": [
                    {
                        "name": "Hotel Park Dunaj",
                        "country_name": "Slovakia",
                        "city": "Bratislava",
                        "url": "https://hotelparkdunaj.sk",
                        "type": "business hotel",
                        "rooms": 64,
                        "stars": 4,
                    }
                ]
            }

            with raw_json.open("w", encoding="utf-8") as handle:
                json.dump(payload, handle)

            run(raw_json, output_csv, metadata_json)

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                normalized_rows = list(csv.DictReader(handle))

        self.assertEqual(len(normalized_rows), 1)
        self.assertEqual(normalized_rows[0]["account_name"], "Hotel Park Dunaj")
        self.assertEqual(normalized_rows[0]["hotel_type"], "business hotel")
        self.assertEqual(normalized_rows[0]["room_count"], "64")

    def test_maps_google_places_style_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            raw_csv = temp_path / "google_places.csv"
            output_csv = temp_path / "normalized_accounts.csv"
            metadata_json = temp_path / "run_metadata.json"

            rows = [
                {
                    "title": "Hotel Devin",
                    "countryCode": "SK",
                    "city": "Bratislava",
                    "website": "https://hoteldevin.sk",
                    "categoryName": "Hotel",
                    "description": "Svetlé izby v modernom hoteli.",
                    "hotelDescription": "Tento moderný hotel sa nachádza v štvrti plnej obchodov.",
                    "hotelStars": "4-hviezdičkový hotel",
                    "totalScore": "4.5",
                    "reviewsCount": "1200",
                }
            ]

            with raw_csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
                writer.writeheader()
                writer.writerows(rows)

            run(raw_csv, output_csv, metadata_json, source_label="google_places")

            with output_csv.open("r", encoding="utf-8", newline="") as handle:
                normalized_rows = list(csv.DictReader(handle))

        self.assertEqual(normalized_rows[0]["country"], "SK")
        self.assertEqual(normalized_rows[0]["hotel_type"], "Hotel")
        self.assertEqual(normalized_rows[0]["star_rating"], "4-hviezdičkový hotel")
        self.assertEqual(normalized_rows[0]["google_rating"], "4.5")
        self.assertEqual(normalized_rows[0]["review_volume"], "1200")
        self.assertEqual(normalized_rows[0]["raw_description"], "Svetlé izby v modernom hoteli.")
        self.assertEqual(normalized_rows[0]["raw_hotel_description"], "Tento moderný hotel sa nachádza v štvrti plnej obchodov.")
