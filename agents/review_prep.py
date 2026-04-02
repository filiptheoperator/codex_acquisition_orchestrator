from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.io_utils import load_yaml, read_csv_rows, write_csv_rows
from shared.validators import normalize_text


REVIEW_FIELDS = [
    "account_name",
    "country",
    "region_city",
    "website",
    "hotel_type",
    "room_count",
    "star_rating",
    "google_rating",
    "review_volume",
    "icp_fit_score",
    "fit_class",
    "status_recommendation",
    "priority",
    "confidence",
    "review_reason",
    "disqualifier_reason",
    "raw_description",
    "raw_hotel_description",
    "Manual Confirmed",
    "Final Status",
    "Final Batch",
    "Apollo Ready",
    "Ownership Type",
    "Independent / Chain",
    "Direct Booking Strength",
    "OTA Dependency Signal",
    "Digital Maturity",
    "PMS / Booking Engine Signal",
    "Visible Operational Complexity",
    "Website Quality",
    "Main Bottleneck",
    "Property Notes",
    "Research Notes",
    "Last Reviewed Date",
    "Seasonality Note",
    "Commercial Complexity",
    "Potential Use Case",
    "Language",
    "Urgency Indicator",
    "source",
]

FIT_ORDER = {"Keep": 0, "Review": 1, "Reject": 2}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
FILL_BY_FIT = {
    "Keep": "EAF4E2",
    "Review": "FFF4CC",
    "Reject": "F4CCCC",
}


def _recommended_batch(row: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    confidence = normalize_text(row.get("confidence"))
    status = normalize_text(row.get("status_recommendation"))

    if fit_class == "Keep" and confidence in {"confirmed", "inferred"} and status in {"Prioritized", "Researching"}:
        return "Batch 1"
    if fit_class in {"Keep", "Review"} and status in {"Prioritized", "Researching"}:
        return "Batch 2"
    if fit_class == "Review":
        return "Batch 3"
    return ""


def _final_status_default(row: dict, clickup_schema: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    status = normalize_text(row.get("status_recommendation"))

    if fit_class == "Reject":
        return clickup_schema["status_normalization"]["rejected"]
    if status in clickup_schema["allowed_statuses"]:
        return status
    return clickup_schema["defaults"]["status"]


def _apollo_ready_default(row: dict) -> str:
    fit_class = normalize_text(row.get("fit_class"))
    confidence = normalize_text(row.get("confidence"))
    if fit_class == "Keep" and confidence in {"confirmed", "inferred"}:
        return "Yes"
    return "No"


def _independent_chain_default(row: dict) -> str:
    disqualifier_reason = normalize_text(row.get("disqualifier_reason"))
    if "chain_or_brand_detected" in disqualifier_reason:
        return "Chain"
    if normalize_text(row.get("fit_class")) in {"Keep", "Review"}:
        return "Independent candidate"
    return ""


def _website_quality_default(row: dict) -> str:
    website = normalize_text(row.get("website"))
    if not website:
        return "Missing"
    return "Needs review"


def _language_default(clickup_schema: dict) -> str:
    return normalize_text(clickup_schema.get("defaults", {}).get("language")) or ""


def _build_review_row(row: dict, clickup_schema: dict) -> dict:
    review_reason = normalize_text(row.get("review_reason"))
    disqualifier_reason = normalize_text(row.get("disqualifier_reason"))

    return {
        "account_name": normalize_text(row.get("account_name")),
        "country": normalize_text(row.get("country")),
        "region_city": normalize_text(row.get("region_city")),
        "website": normalize_text(row.get("website")),
        "hotel_type": normalize_text(row.get("hotel_type")),
        "room_count": normalize_text(row.get("room_count")),
        "star_rating": normalize_text(row.get("star_rating")),
        "google_rating": normalize_text(row.get("google_rating")),
        "review_volume": normalize_text(row.get("review_volume")),
        "icp_fit_score": normalize_text(row.get("icp_fit_score")),
        "fit_class": normalize_text(row.get("fit_class")),
        "status_recommendation": normalize_text(row.get("status_recommendation")),
        "priority": normalize_text(row.get("priority")),
        "confidence": normalize_text(row.get("confidence")),
        "review_reason": review_reason,
        "disqualifier_reason": disqualifier_reason,
        "raw_description": normalize_text(row.get("raw_description")),
        "raw_hotel_description": normalize_text(row.get("raw_hotel_description")),
        "Manual Confirmed": "",
        "Final Status": _final_status_default(row, clickup_schema),
        "Final Batch": _recommended_batch(row),
        "Apollo Ready": _apollo_ready_default(row),
        "Ownership Type": normalize_text(row.get("Ownership Type")),
        "Independent / Chain": normalize_text(row.get("Independent / Chain")) or _independent_chain_default(row),
        "Direct Booking Strength": normalize_text(row.get("Direct Booking Strength")),
        "OTA Dependency Signal": normalize_text(row.get("OTA Dependency Signal")),
        "Digital Maturity": normalize_text(row.get("Digital Maturity")),
        "PMS / Booking Engine Signal": normalize_text(row.get("PMS / Booking Engine Signal")),
        "Visible Operational Complexity": normalize_text(row.get("Visible Operational Complexity")),
        "Website Quality": normalize_text(row.get("Website Quality")) or _website_quality_default(row),
        "Main Bottleneck": normalize_text(row.get("Main Bottleneck")),
        "Property Notes": normalize_text(row.get("Property Notes")),
        "Research Notes": normalize_text(row.get("Research Notes")) or review_reason or disqualifier_reason,
        "Last Reviewed Date": datetime.now().date().isoformat(),
        "Seasonality Note": normalize_text(row.get("Seasonality Note")),
        "Commercial Complexity": normalize_text(row.get("Commercial Complexity")),
        "Potential Use Case": normalize_text(row.get("Potential Use Case")),
        "Language": normalize_text(row.get("Language")) or _language_default(clickup_schema),
        "Urgency Indicator": normalize_text(row.get("Urgency Indicator")),
        "source": normalize_text(row.get("source")),
    }


def _sort_rows(rows: list[dict]) -> list[dict]:
    return sorted(
        rows,
        key=lambda row: (
            FIT_ORDER.get(normalize_text(row.get("fit_class")), 99),
            PRIORITY_ORDER.get(normalize_text(row.get("priority")), 99),
            -int(normalize_text(row.get("icp_fit_score")) or "0"),
            normalize_text(row.get("account_name")).lower(),
        ),
    )


def _write_workbook(path: str | Path, rows: list[dict]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Review"

    sheet.append(REVIEW_FIELDS)
    header_fill = PatternFill(fill_type="solid", fgColor="D9EAD3")
    header_font = Font(bold=True)

    for col_idx, field in enumerate(REVIEW_FIELDS, start=1):
        cell = sheet.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        width = max(14, min(28, len(field) + 2))
        sheet.column_dimensions[cell.column_letter].width = width

    for row in rows:
        values = [row.get(field, "") for field in REVIEW_FIELDS]
        sheet.append(values)
        current_row = sheet.max_row
        fit_class = normalize_text(row.get("fit_class"))
        fill_color = FILL_BY_FIT.get(fit_class)
        if fill_color:
            fit_cell = sheet.cell(row=current_row, column=REVIEW_FIELDS.index("fit_class") + 1)
            fit_cell.fill = PatternFill(fill_type="solid", fgColor=fill_color)

    sheet.freeze_panes = "A2"
    workbook.save(path)


def run(input_csv: str | Path, csv_output: str | Path, workbook_output: str | Path) -> tuple[Path, Path]:
    clickup_schema = load_yaml(REPO_ROOT / "config" / "clickup_schema.yaml")
    batch_rules = load_yaml(REPO_ROOT / "config" / "batch_rules.yaml")

    rows = read_csv_rows(input_csv)
    review_rows = [_build_review_row(row, clickup_schema) for row in rows]
    sorted_rows = _sort_rows(review_rows)

    expected_review_fields = batch_rules.get("review_columns_expected", [])
    for field in expected_review_fields:
        if field not in REVIEW_FIELDS:
            raise ValueError(f"Missing expected review field: {field}")

    write_csv_rows(csv_output, REVIEW_FIELDS, sorted_rows)
    _write_workbook(workbook_output, sorted_rows)
    return Path(csv_output), Path(workbook_output)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare human review CSV and workbook from scored accounts.")
    parser.add_argument("--input", required=True, help="Path to accounts_scored.csv")
    parser.add_argument("--csv-output", required=True, help="Path to review_sheet.csv")
    parser.add_argument("--workbook-output", required=True, help="Path to review_workbook.xlsx")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run(args.input, args.csv_output, args.workbook_output)


if __name__ == "__main__":
    main()
