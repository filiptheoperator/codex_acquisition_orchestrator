from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.io_utils import write_csv_rows
from shared.validators import normalize_text


NORMALIZED_FIELDS = [
    "account_name",
    "country",
    "region_city",
    "website",
    "hotel_type",
    "room_count",
    "star_rating",
    "google_rating",
    "review_volume",
    "raw_description",
    "raw_hotel_description",
    "source",
]

FIELD_ALIASES = {
    "account_name": [
        "account_name",
        "hotel_name",
        "name",
        "property_name",
        "company_name",
        "title",
    ],
    "country": ["country", "country_name", "nation", "country_code", "countrycode"],
    "region_city": [
        "region_city",
        "city",
        "region",
        "location",
        "city_region",
        "city_name",
        "address_city",
    ],
    "website": ["website", "url", "site", "domain", "web"],
    "hotel_type": ["hotel_type", "property_type", "type", "category", "accommodation_type", "category_name", "categoryname"],
    "room_count": ["room_count", "rooms", "number_of_rooms", "room_total", "rooms_count"],
    "star_rating": ["star_rating", "stars", "rating_stars", "hotel_stars", "hotelstars", "class"],
    "google_rating": ["google_rating", "rating", "total_score", "totalscore"],
    "review_volume": ["review_volume", "reviews", "reviews_count", "reviewscount"],
    "raw_description": ["raw_description", "description", "desc"],
    "raw_hotel_description": ["raw_hotel_description", "hotel_description", "hoteldescription"],
}


def _normalize_key(text: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "_" for ch in text).strip("_")


def _read_csv_input(path: Path) -> list[dict]:
    import csv

    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _read_json_input(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    if isinstance(payload, list):
        return [row for row in payload if isinstance(row, dict)]
    if isinstance(payload, dict):
        for key in ("items", "results", "data", "records"):
            value = payload.get(key)
            if isinstance(value, list):
                return [row for row in value if isinstance(row, dict)]
    raise ValueError("Unsupported JSON input format. Expected a list of objects or an object containing items/results/data/records.")


def _read_rows(path: Path) -> list[dict]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return _read_csv_input(path)
    if suffix == ".json":
        return _read_json_input(path)
    raise ValueError(f"Unsupported input type: {suffix}")


def _build_alias_lookup(columns: list[str]) -> dict[str, str]:
    normalized_lookup = {_normalize_key(column): column for column in columns}
    alias_lookup: dict[str, str] = {}

    for normalized_field, aliases in FIELD_ALIASES.items():
        for alias in aliases:
            match = normalized_lookup.get(_normalize_key(alias))
            if match:
                alias_lookup[normalized_field] = match
                break

    return alias_lookup


def _value_from_row(row: dict, alias_lookup: dict[str, str], field: str) -> str:
    column_name = alias_lookup.get(field)
    if not column_name:
        return ""
    return normalize_text(row.get(column_name))


def _dedupe_key(row: dict) -> tuple[str, str]:
    return (
        normalize_text(row.get("account_name")).lower(),
        normalize_text(row.get("website")).lower(),
    )


def run(
    input_path: str | Path,
    output_csv: str | Path,
    metadata_json: str | Path,
    source_label: str | None = None,
    dedupe: bool = False,
) -> tuple[Path, Path]:
    input_file = Path(input_path)
    raw_rows = _read_rows(input_file)
    original_columns = list(raw_rows[0].keys()) if raw_rows else []
    alias_lookup = _build_alias_lookup(original_columns)

    normalized_rows: list[dict] = []
    seen_keys: set[tuple[str, str]] = set()

    for row in raw_rows:
        normalized_row = {field: _value_from_row(row, alias_lookup, field) for field in NORMALIZED_FIELDS if field != "source"}
        normalized_row["source"] = source_label or input_file.name

        if dedupe:
            dedupe_key = _dedupe_key(normalized_row)
            if dedupe_key in seen_keys:
                continue
            seen_keys.add(dedupe_key)
        normalized_rows.append(normalized_row)

    write_csv_rows(output_csv, NORMALIZED_FIELDS, normalized_rows)

    metadata = {
        "input_path": str(input_file),
        "input_type": input_file.suffix.lower(),
        "source_label": source_label or input_file.name,
        "row_count_in": len(raw_rows),
        "row_count_out": len(normalized_rows),
        "dedupe_enabled": dedupe,
        "deduplicated_count": len(raw_rows) - len(normalized_rows),
        "original_columns": original_columns,
        "column_mapping": alias_lookup,
    }

    metadata_path = Path(metadata_json)
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with metadata_path.open("w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2, ensure_ascii=True)

    return Path(output_csv), metadata_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Normalize raw CSV/JSON hotel account inputs into the internal account schema.")
    parser.add_argument("--input", required=True, help="Path to raw CSV or JSON input")
    parser.add_argument("--output", required=True, help="Path to normalized_accounts.csv")
    parser.add_argument("--metadata-output", required=True, help="Path to run_metadata.json")
    parser.add_argument("--source-label", help="Optional stable source label")
    parser.add_argument("--dedupe", action="store_true", help="Optional: deduplicate rows by account_name + website")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run(args.input, args.output, args.metadata_output, source_label=args.source_label, dedupe=args.dedupe)


if __name__ == "__main__":
    main()
