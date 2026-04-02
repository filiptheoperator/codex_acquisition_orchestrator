from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.io_utils import load_yaml, read_csv_rows, write_csv_rows
from shared.validators import normalize_text

FIT_ORDER = {"Keep": 0, "Review": 1, "Reject": 2}
STATUS_ORDER = {"Prioritized": 0, "Researching": 1, "New": 2, "Activated": 3, "Not a Fit": 4}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}


def _preferred_value(row: dict, *keys: str) -> str:
    for key in keys:
        value = normalize_text(row.get(key))
        if value:
            return value
    return ""


def _validate_reviewed_input(rows: list[dict], review_contract: dict, schema: dict, batch_rules: dict) -> None:
    required_columns = set(review_contract["reviewed_csv_contract"]["required_columns"])
    allowed_manual_confirmed = set(review_contract["reviewed_csv_contract"]["allowed_values"]["manual_confirmed"])
    allowed_apollo_ready = set(review_contract["reviewed_csv_contract"]["allowed_values"]["apollo_ready"])
    allowed_statuses = set(schema["allowed_statuses"])
    allowed_batches = set(batch_rules["batch_labels"])

    if not rows:
        return

    actual_columns = set(rows[0].keys())
    missing_columns = sorted(required_columns - actual_columns)
    if missing_columns:
        raise ValueError(f"Reviewed CSV missing required columns: {', '.join(missing_columns)}")

    for index, row in enumerate(rows, start=2):
        manual_confirmed = _preferred_value(row, "Manual Confirmed")
        if manual_confirmed not in allowed_manual_confirmed:
            raise ValueError(f"Invalid Manual Confirmed value on row {index}: {manual_confirmed}")

        apollo_ready = _preferred_value(row, "Apollo Ready")
        if apollo_ready not in allowed_apollo_ready:
            raise ValueError(f"Invalid Apollo Ready value on row {index}: {apollo_ready}")

        final_status = _preferred_value(row, "Final Status")
        if final_status and final_status not in allowed_statuses:
            raise ValueError(f"Invalid Final Status on row {index}: {final_status}")

        final_batch = _preferred_value(row, "Final Batch")
        if final_batch and final_batch not in allowed_batches:
            raise ValueError(f"Invalid Final Batch on row {index}: {final_batch}")


def _normalize_status(row: dict, schema: dict) -> str:
    allowed_statuses = set(schema["allowed_statuses"])
    final_status = _preferred_value(row, "Final Status", "final_status", "status", "status_recommendation")
    if not final_status:
        final_status = schema["defaults"]["status"]

    if final_status == "Keep":
        final_status = schema["status_normalization"]["keep_default"]
    elif final_status == "Reject":
        final_status = schema["status_normalization"]["rejected"]

    if final_status not in allowed_statuses:
        raise ValueError(f"Invalid ClickUp status: {final_status}")
    return final_status


def _normalize_batch(row: dict, batch_rules: dict, status: str) -> str:
    batch = _preferred_value(row, "Final Batch", "final_batch", "batch")
    if not batch:
        return ""

    allowed_batches = set(batch_rules["batch_labels"])
    if batch not in allowed_batches:
        raise ValueError(f"Invalid batch label: {batch}")
    if status == "Not a Fit":
        return ""
    return batch


def _compose_fit_rationale(row: dict, status: str) -> str:
    fit_class = _preferred_value(row, "fit_class")
    score = _preferred_value(row, "icp_fit_score")
    priority = _preferred_value(row, "priority")
    review_reason = _preferred_value(row, "review_reason")
    disqualifier_reason = _preferred_value(row, "disqualifier_reason")

    parts: list[str] = []
    if fit_class:
        parts.append(f"Fit class: {fit_class}")
    if score:
        parts.append(f"ICP fit score: {score}")
    if priority:
        parts.append(f"Priority: {priority}")
    if status:
        parts.append(f"Status: {status}")
    if review_reason:
        parts.append(f"Review reason: {review_reason.replace('_', ' ')}")
    if disqualifier_reason:
        parts.append(f"Disqualifier: {disqualifier_reason.replace('_', ' ')}")
    return " | ".join(parts)


def _merge_research_notes(row: dict, status: str) -> str:
    existing = _preferred_value(row, "Research Notes", "research_notes")
    rationale = _compose_fit_rationale(row, status)
    if existing and rationale:
        if rationale.lower() in existing.lower():
            return existing
        return f"{existing} | {rationale}"
    return existing or rationale


def _export_row_payload(row: dict, schema: dict, status: str, include_rationale: bool) -> dict:
    return {
        "Account Name": _preferred_value(row, "Account Name", "account_name"),
        "Country": _preferred_value(row, "Country", "country"),
        "Region / City": _preferred_value(row, "Region / City", "region_city"),
        "Website": _preferred_value(row, "Website", "website"),
        "Hotel Type": _preferred_value(row, "Hotel Type", "hotel_type"),
        "Room Count": _preferred_value(row, "Room Count", "room_count"),
        "Star Rating": _preferred_value(row, "Star Rating", "star_rating"),
        "ICP Fit Score": _preferred_value(row, "ICP Fit Score", "icp_fit_score"),
        "Priority": _preferred_value(row, "Priority", "priority"),
        "Owner": _preferred_value(row, "Owner", "owner") or schema["defaults"]["owner"],
        "Ownership Type": _preferred_value(row, "Ownership Type", "ownership_type"),
        "Independent / Chain": _preferred_value(row, "Independent / Chain", "independent_chain"),
        "Direct Booking Strength": _preferred_value(row, "Direct Booking Strength", "direct_booking_strength"),
        "OTA Dependency Signal": _preferred_value(row, "OTA Dependency Signal", "ota_dependency_signal"),
        "Digital Maturity": _preferred_value(row, "Digital Maturity", "digital_maturity"),
        "PMS / Booking Engine Signal": _preferred_value(row, "PMS / Booking Engine Signal", "pms_booking_engine_signal"),
        "Visible Operational Complexity": _preferred_value(row, "Visible Operational Complexity", "visible_operational_complexity"),
        "Website Quality": _preferred_value(row, "Website Quality", "website_quality"),
        "Main Bottleneck": _preferred_value(row, "Main Bottleneck", "main_bottleneck"),
        "Property Notes": _preferred_value(row, "Property Notes", "property_notes"),
        "Research Notes": _merge_research_notes(row, status) if include_rationale else _preferred_value(row, "Research Notes", "research_notes", "review_reason"),
        "Source": _preferred_value(row, "Source", "source"),
        "Last Reviewed Date": _preferred_value(row, "Last Reviewed Date", "last_reviewed_date"),
        "Google Rating": _preferred_value(row, "Google Rating", "google_rating"),
        "Review Volume": _preferred_value(row, "Review Volume", "review_volume"),
        "Seasonality Note": _preferred_value(row, "Seasonality Note", "seasonality_note"),
        "Commercial Complexity": _preferred_value(row, "Commercial Complexity", "commercial_complexity"),
        "Potential Use Case": _preferred_value(row, "Potential Use Case", "potential_use_case"),
        "Language": _preferred_value(row, "Language", "language") or schema["defaults"].get("language", ""),
        "Urgency Indicator": _preferred_value(row, "Urgency Indicator", "urgency_indicator"),
    }


def sort_export_rows(rows: list[dict]) -> list[dict]:
    def sort_key(row: dict) -> tuple:
        fit_class = _preferred_value(row, "fit_class", "Fit Class")
        status = _preferred_value(row, "Final Status", "status_recommendation", "Status")
        priority = _preferred_value(row, "Priority", "priority")
        score_text = _preferred_value(row, "ICP Fit Score", "icp_fit_score")
        try:
            score = int(float(score_text)) if score_text else 0
        except ValueError:
            score = 0
        return (
            FIT_ORDER.get(fit_class, 99),
            STATUS_ORDER.get(status, 99),
            PRIORITY_ORDER.get(priority, 99),
            -score,
            _preferred_value(row, "Account Name", "account_name").lower(),
        )

    return sorted(rows, key=sort_key)


def _build_export_row(row: dict, schema: dict, batch_rules: dict) -> dict:
    status = _normalize_status(row, schema)
    batch = _normalize_batch(row, batch_rules, status)

    if status == "Not a Fit" or not batch:
        return {}

    export_row = _export_row_payload(row, schema, status, include_rationale=False)

    return {"batch_label": batch, "row": export_row}


def build_full_export_row(row: dict, schema: dict) -> dict:
    status = _normalize_status(row, schema)
    return _export_row_payload(row, schema, status, include_rationale=True)


def run(input_csv: str | Path, output_dir: str | Path) -> list[Path]:
    schema = load_yaml(REPO_ROOT / "config" / "clickup_schema.yaml")
    batch_rules = load_yaml(REPO_ROOT / "config" / "batch_rules.yaml")
    review_contract = load_yaml(REPO_ROOT / "config" / "review_contract.yaml")
    rows = read_csv_rows(input_csv)
    _validate_reviewed_input(rows, review_contract, schema, batch_rules)

    exports_by_batch: dict[str, list[dict]] = {label: [] for label in batch_rules["batch_labels"]}
    for row in rows:
        export_row = _build_export_row(row, schema, batch_rules)
        if not export_row:
            continue
        exports_by_batch[export_row["batch_label"]].append(export_row["row"])

    output_dir_path = Path(output_dir)
    output_dir_path.mkdir(parents=True, exist_ok=True)
    written_files: list[Path] = []

    for batch_label in batch_rules["batch_labels"]:
        filename = f"CLICKUP_IMPORT_{batch_label.upper().replace(' ', '_')}_FINAL.csv"
        output_path = output_dir_path / filename
        write_csv_rows(output_path, schema["import_columns"], exports_by_batch[batch_label])
        written_files.append(output_path)

    return written_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export reviewed accounts into ClickUp-ready batch CSV files.")
    parser.add_argument("--input", required=True, help="Path to reviewed accounts CSV")
    parser.add_argument("--output-dir", required=True, help="Directory for final ClickUp batch exports")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run(args.input, args.output_dir)


if __name__ == "__main__":
    main()
