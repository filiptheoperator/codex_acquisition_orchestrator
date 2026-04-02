from __future__ import annotations

import argparse
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agents.clickup_export import build_full_export_row, sort_export_rows, _validate_reviewed_input
from shared.io_utils import load_yaml, read_csv_rows, write_csv_rows
from shared.validators import normalize_text


def _slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", normalize_text(value))
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    cleaned = []
    for char in ascii_text:
        if char.isalnum():
            cleaned.append(char.upper())
        else:
            cleaned.append("_")
    slug = "".join(cleaned)
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug.strip("_")


def _most_common_location_part(rows: list[dict], key: str, fallback: str) -> str:
    counts = Counter(normalize_text(row.get(key)) for row in rows if normalize_text(row.get(key)))
    if not counts:
        return fallback
    return counts.most_common(1)[0][0]


def derive_export_filename(rows: list[dict], export_date: date | None = None) -> str:
    country = _most_common_location_part(rows, "country", "MULTI_COUNTRY")
    region = _most_common_location_part(rows, "region_city", "MULTI_REGION")
    country_slug = _slugify(country) or "MULTI_COUNTRY"
    region_slug = _slugify(region) or "MULTI_REGION"
    current_date = export_date or date.today()
    return f"CLICKUP_IMPORT_FULL_{country_slug}_{region_slug}_{current_date.isoformat()}.csv"


def run(input_csv: str | Path, output_csv: str | Path | None = None, output_dir: str | Path | None = None) -> Path:
    schema = load_yaml(REPO_ROOT / "config" / "clickup_schema.yaml")
    batch_rules = load_yaml(REPO_ROOT / "config" / "batch_rules.yaml")
    review_contract = load_yaml(REPO_ROOT / "config" / "review_contract.yaml")
    rows = read_csv_rows(input_csv)
    _validate_reviewed_input(rows, review_contract, schema, batch_rules)

    export_rows: list[dict] = []
    for row in rows:
        export_rows.append(build_full_export_row(row, schema))

    sorted_export_rows = sort_export_rows(export_rows)
    if output_csv is None:
        if output_dir is None:
            raise ValueError("Either output_csv or output_dir must be provided.")
        output_csv = Path(output_dir) / derive_export_filename(rows)
    write_csv_rows(output_csv, schema["import_columns"], sorted_export_rows)
    return Path(output_csv)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create one full final ClickUp export CSV from reviewed account data, keeping every lead and sorting from best fit to weakest fit.")
    parser.add_argument("--input", required=True, help="Path to reviewed accounts CSV")
    parser.add_argument("--output", help="Exact output path for the final export CSV")
    parser.add_argument("--output-dir", help="Directory where the final export CSV should be written with an auto-generated location-based filename")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not args.output and not args.output_dir:
        parser.error("Provide either --output or --output-dir.")
    run(args.input, output_csv=args.output, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
