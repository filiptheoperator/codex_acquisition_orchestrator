from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.io_utils import read_csv_rows, write_csv_rows
from shared.validators import normalize_text


def _sample_manual_confirmed(row: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    if fit_class == "Reject":
        return "No"
    return "Yes"


def _sample_final_batch(row: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    region_city = normalize_text(row.get("region_city"))
    suggested_batch = normalize_text(row.get("Final Batch"))

    if fit_class == "Reject":
        return ""
    if fit_class == "Review" and region_city not in {"Bratislava", "Bratislava Region"}:
        return ""
    return suggested_batch


def _sample_final_status(row: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    status = normalize_text(row.get("Final Status"))
    if fit_class == "Reject":
        return "Not a Fit"
    return status or "Researching"


def _sample_apollo_ready(row: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    final_batch = _sample_final_batch(row)
    if fit_class == "Keep" and final_batch == "Batch 1":
        return "Yes"
    return "No"


def _sample_property_notes(row: dict) -> str:
    hotel_type = normalize_text(row.get("hotel_type"))
    room_count = normalize_text(row.get("room_count"))
    region_city = normalize_text(row.get("region_city"))
    if not hotel_type and not room_count and not region_city:
        return ""
    parts = [part for part in [hotel_type, f"{room_count} rooms" if room_count else "", region_city] if part]
    return " | ".join(parts)


def _sample_research_notes(row: dict) -> str:
    return normalize_text(row.get("Research Notes")) or normalize_text(row.get("review_reason")) or normalize_text(row.get("disqualifier_reason"))


def run(input_csv: str | Path, output_csv: str | Path) -> Path:
    rows = read_csv_rows(input_csv)
    if not rows:
        write_csv_rows(output_csv, [], [])
        return Path(output_csv)

    fieldnames = list(rows[0].keys())
    updated_rows: list[dict] = []
    for row in rows:
        updated_row = dict(row)
        updated_row["Manual Confirmed"] = _sample_manual_confirmed(row)
        updated_row["Final Status"] = _sample_final_status(row)
        updated_row["Final Batch"] = _sample_final_batch(row)
        updated_row["Apollo Ready"] = _sample_apollo_ready(row)
        updated_row["Property Notes"] = _sample_property_notes(row)
        updated_row["Research Notes"] = _sample_research_notes(row)
        updated_rows.append(updated_row)

    write_csv_rows(output_csv, fieldnames, updated_rows)
    return Path(output_csv)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a consistent reviewed CSV sample from a generated review sheet.")
    parser.add_argument("--input", required=True, help="Path to review_sheet.csv")
    parser.add_argument("--output", required=True, help="Path to reviewed_accounts.csv")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run(args.input, args.output)


if __name__ == "__main__":
    main()
