from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.io_utils import read_csv_rows, write_csv_rows
from shared.validators import normalize_text, normalize_text_lower


def _first_sentence(text: str, max_len: int = 220) -> str:
    text = normalize_text(text)
    if not text:
        return ""
    for separator in [". ", "! ", "? "]:
        if separator in text:
            text = text.split(separator, 1)[0].strip()
            break
    if len(text) > max_len:
        text = text[: max_len - 3].rstrip() + "..."
    return text


def _combined_text(row: dict) -> str:
    return " ".join(
        part
        for part in [
            normalize_text(row.get("raw_description")),
            normalize_text(row.get("raw_hotel_description")),
        ]
        if part
    ).strip()


def _infer_operational_complexity(text: str) -> str:
    lowered = normalize_text_lower(text)
    signals = []
    if any(token in lowered for token in ["wellness", "spa"]):
        signals.append("wellness")
    if any(token in lowered for token in ["restaurant", "reštaur", "bar", "terrace", "terasa"]):
        signals.append("food-and-beverage")
    if any(token in lowered for token in ["conference", "event", "meeting", "kongres"]):
        signals.append("events")
    if any(token in lowered for token in ["apart", "residence"]):
        signals.append("mixed-accommodation")
    return ", ".join(signals)


def _infer_potential_use_case(text: str) -> str:
    lowered = normalize_text_lower(text)
    if any(token in lowered for token in ["wellness", "spa"]):
        return "Guest communication and upsell automation"
    if any(token in lowered for token in ["business", "conference", "event", "meeting"]):
        return "Lead handling and direct booking support"
    if "restaurant" in lowered or "reštaur" in lowered:
        return "Direct booking capture and guest communication"
    if lowered:
        return "AI Opportunity Audit"
    return ""


def _infer_main_bottleneck(row: dict, text: str) -> str:
    if not normalize_text(row.get("room_count")):
        return "Need qualification of size and business model"
    lowered = normalize_text_lower(text)
    if any(token in lowered for token in ["wellness", "spa", "restaurant", "conference"]):
        return "Operational complexity may dilute focus and direct booking"
    return ""


def _infer_direct_booking_strength(row: dict) -> str:
    website = normalize_text(row.get("website"))
    if not website:
        return "Weak"
    return "Needs review"


def _infer_digital_maturity(row: dict) -> str:
    website = normalize_text(row.get("website"))
    if not website:
        return "Low"
    return "Needs review"


def _infer_ota_dependency(text: str) -> str:
    lowered = normalize_text_lower(text)
    if any(token in lowered for token in ["booking.com", "expedia", "ota"]):
        return "Possible"
    return ""


def _infer_urgency(row: dict) -> str:
    review_volume = normalize_text(row.get("review_volume"))
    try:
        review_count = int(float(review_volume)) if review_volume else 0
    except ValueError:
        review_count = 0
    if review_count >= 1000:
        return "High"
    if review_count >= 300:
        return "Medium"
    return ""


def _independent_chain_hint(row: dict) -> str:
    disqualifier = normalize_text(row.get("disqualifier_reason"))
    if "chain_or_brand_detected" in disqualifier:
        return "Chain"
    if normalize_text(row.get("fit_class")) in {"Keep", "Review"}:
        return "Independent candidate"
    return ""


OUTPUT_FIELDS = [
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
    "fit_class",
    "status_recommendation",
    "confidence",
    "priority",
    "icp_fit_score",
    "disqualifier_reason",
    "review_reason",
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
    "Seasonality Note",
    "Commercial Complexity",
    "Potential Use Case",
    "Language",
    "Urgency Indicator",
]


def run(input_csv: str | Path, output_csv: str | Path) -> Path:
    rows = read_csv_rows(input_csv)
    output_rows: list[dict] = []

    for row in rows:
        text = _combined_text(row)
        property_notes = _first_sentence(
            normalize_text(row.get("raw_hotel_description")) or normalize_text(row.get("raw_description"))
        )
        research_notes = _first_sentence(text, max_len=320)

        output_row = dict(row)
        output_row["Ownership Type"] = ""
        output_row["Independent / Chain"] = _independent_chain_hint(row)
        output_row["Direct Booking Strength"] = _infer_direct_booking_strength(row)
        output_row["OTA Dependency Signal"] = _infer_ota_dependency(text)
        output_row["Digital Maturity"] = _infer_digital_maturity(row)
        output_row["PMS / Booking Engine Signal"] = ""
        output_row["Visible Operational Complexity"] = _infer_operational_complexity(text)
        output_row["Website Quality"] = "Missing" if not normalize_text(row.get("website")) else "Needs review"
        output_row["Main Bottleneck"] = _infer_main_bottleneck(row, text)
        output_row["Property Notes"] = property_notes
        output_row["Research Notes"] = (
            research_notes
            or normalize_text(row.get("review_reason"))
            or normalize_text(row.get("disqualifier_reason"))
        )
        output_row["Seasonality Note"] = ""
        output_row["Commercial Complexity"] = ""
        output_row["Potential Use Case"] = _infer_potential_use_case(text)
        output_row["Language"] = "Slovak"
        output_row["Urgency Indicator"] = _infer_urgency(row)
        output_rows.append(output_row)

    write_csv_rows(output_csv, OUTPUT_FIELDS, output_rows)
    return Path(output_csv)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Turn raw hotel descriptions into notes and business field hints.")
    parser.add_argument("--input", required=True, help="Path to accounts_scored.csv")
    parser.add_argument("--output", required=True, help="Path to accounts_enriched_for_review.csv")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run(args.input, args.output)


if __name__ == "__main__":
    main()
