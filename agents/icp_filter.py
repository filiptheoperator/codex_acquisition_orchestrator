from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.io_utils import load_yaml, read_csv_rows, write_csv_rows
from shared.validators import normalize_text, normalize_text_lower, parse_int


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
]


def contains_any(text: str, patterns: list[str]) -> bool:
    return any(pattern.lower() in text for pattern in patterns)


def resolve_icp_brief_path(icp_profile: str | None = None, icp_brief_path: str | Path | None = None) -> Path:
    if icp_brief_path:
        return Path(icp_brief_path)
    profile_name = normalize_text(icp_profile) or "bratislava"
    profile_path = REPO_ROOT / "config" / "icp_profiles" / f"{profile_name}.yaml"
    if profile_path.exists():
        return profile_path
    if profile_name == "bratislava":
        return REPO_ROOT / "config" / "icp_brief.yaml"
    raise ValueError(f"Unknown ICP profile: {profile_name}")


def score_row(row: dict, icp_brief: dict, disqualifiers: dict) -> dict:
    country = normalize_text(row.get("country"))
    region_city = normalize_text(row.get("region_city"))
    hotel_type = normalize_text(row.get("hotel_type"))
    star_rating_raw = row.get("star_rating")
    room_count_raw = row.get("room_count")
    google_rating = normalize_text(row.get("google_rating"))
    review_volume = normalize_text(row.get("review_volume"))
    raw_description = normalize_text(row.get("raw_description"))
    raw_hotel_description = normalize_text(row.get("raw_hotel_description"))
    website = normalize_text(row.get("website"))
    account_name = normalize_text(row.get("account_name"))
    source = normalize_text(row.get("source"))

    combined_text = " ".join(
        [
            normalize_text_lower(account_name),
            normalize_text_lower(hotel_type),
            normalize_text_lower(website),
        ]
    )
    descriptive_text = " ".join(
        [
            normalize_text_lower(account_name),
            normalize_text_lower(hotel_type),
            normalize_text_lower(raw_description),
            normalize_text_lower(raw_hotel_description),
        ]
    )
    identity_text = " ".join(
        [
            normalize_text_lower(account_name),
            normalize_text_lower(hotel_type),
        ]
    )

    allowed_countries = {
        item.lower() for item in icp_brief["filters"]["geography"]["country_allowlist"]
    }
    priority_regions = {
        item.lower() for item in icp_brief["filters"]["geography"]["priority_regions"]
    }
    priority_districts = {
        item.lower() for item in icp_brief["filters"]["geography"].get("priority_districts", [])
    }
    keep_types = {
        item.lower() for item in icp_brief["filters"]["property_type"]["keep_types"]
    }
    review_types = {
        item.lower() for item in icp_brief["filters"]["property_type"]["review_only_types"]
    }
    allowed_stars = {int(value) for value in icp_brief["filters"]["star_rating"]["allowed"]}
    min_rooms = int(icp_brief["filters"]["room_count"]["min"])
    max_rooms = int(icp_brief["filters"]["room_count"]["max"])
    chain_keywords = disqualifiers["chain_detection"]["reject_keywords"]
    hard_reject_types = [value.lower() for value in disqualifiers["hard_rejects"]["property_class"]]
    borderline_patterns = [value.lower() for value in disqualifiers["borderline_review_patterns"]]

    star_rating = parse_int(star_rating_raw)
    room_count = parse_int(room_count_raw)

    reasons_reject: list[str] = []
    reasons_review: list[str] = []
    score = 0

    if normalize_text_lower(country) not in allowed_countries:
        reasons_reject.append("outside_allowed_country_scope")
    else:
        score += 20

    region_city_lower = normalize_text_lower(region_city)
    geography_match = region_city_lower in priority_regions or region_city_lower in priority_districts
    if geography_match:
        score += 20
    elif normalize_text_lower(country) in allowed_countries:
        reasons_review.append("region_unclear_or_outside_priority_region")

    hotel_type_lower = normalize_text_lower(hotel_type)
    hotel_type_strong = False
    if contains_any(combined_text, chain_keywords):
        reasons_reject.append("chain_or_brand_detected")

    if contains_any(combined_text, hard_reject_types):
        reasons_reject.append("hard_disqualifier_property_type")

    identity_borderline = contains_any(identity_text, borderline_patterns)

    if hotel_type_lower in keep_types:
        score += 20
        hotel_type_strong = True
        if identity_borderline:
            reasons_review.append("mixed_or_apartment_style_identity")
            score -= 10
            hotel_type_strong = False
    elif hotel_type_lower in review_types or contains_any(hotel_type_lower, borderline_patterns):
        reasons_review.append("borderline_property_type")
        score += 10
    elif not hotel_type_lower:
        reasons_review.append("property_type_missing")
    elif "hotel" in hotel_type_lower:
        reasons_review.append("hotel_type_needs_confirmation")
        score += 10
        if identity_borderline:
            reasons_review.append("mixed_or_apartment_style_identity")
            score -= 10
    else:
        reasons_reject.append("non_hotel_first_property_type")

    stars_strong = False
    if star_rating is None:
        reasons_review.append("star_rating_missing")
    elif star_rating in allowed_stars:
        score += 20
        stars_strong = True
    else:
        reasons_reject.append("star_rating_outside_icp")

    room_count_missing_strategy = icp_brief["filters"]["room_count"].get("missing_room_count_strategy", {})
    provisional_keep_allowed = bool(room_count_missing_strategy.get("provisional_keep_if_other_signals_strong"))
    provisional_keep = False

    if room_count is None:
        if provisional_keep_allowed and geography_match and hotel_type_strong and stars_strong and not reasons_reject and not identity_borderline:
            reasons_review.append(room_count_missing_strategy.get("review_reason_when_provisional_keep", "room_count_missing"))
            provisional_keep = True
        else:
            reasons_review.append("room_count_missing")
    elif room_count < min_rooms or room_count > max_rooms:
        reasons_reject.append("room_count_outside_demo_band")
    else:
        score += 20

    premium_positioning_patterns = [
        "boutique",
        "business hotel",
        "old town",
        "city center",
        "wellness",
        "conference",
    ]
    second_wave_patterns = [
        "garni",
        "airport",
        "dock",
        "salvator",
        "bivio",
        "botel",
        "penzion",
        "penzión",
        "activity park",
        "simple",
        "jednoduch",
        "prost",
        "basic",
    ]

    if not reasons_reject:
        if contains_any(descriptive_text, premium_positioning_patterns):
            score += 5
        if contains_any(descriptive_text, second_wave_patterns):
            score -= 5

        review_count = parse_int(review_volume)
        if review_count is not None:
            if review_count >= 1000:
                score += 5
            elif review_count < 120:
                score -= 5

        if website:
            score += 5

    score = max(0, min(score, 100))

    if reasons_reject:
        fit_class = "Reject"
        status = "Not a Fit"
        confidence = "confirmed" if len(reasons_reject) == 1 and not reasons_review else "inferred"
        priority = "Low"
    elif provisional_keep:
        fit_class = "Keep"
        status = room_count_missing_strategy.get("default_status_when_provisional_keep", "Researching")
        confidence = room_count_missing_strategy.get("default_confidence_when_provisional_keep", "needs_review")
        priority = room_count_missing_strategy.get("default_priority_when_provisional_keep", "High")
    elif reasons_review:
        fit_class = "Review"
        status = "Researching"
        confidence = "needs_review"
        priority = "Medium"
    else:
        fit_class = "Keep"
        status = "Prioritized"
        confidence = "confirmed"
        priority = "High"

    return {
        "account_name": account_name,
        "country": country,
        "region_city": region_city,
        "website": website,
        "hotel_type": hotel_type,
        "room_count": normalize_text(room_count_raw),
        "star_rating": normalize_text(star_rating_raw),
        "google_rating": google_rating,
        "review_volume": review_volume,
        "raw_description": raw_description,
        "raw_hotel_description": raw_hotel_description,
        "source": source,
        "fit_class": fit_class,
        "status_recommendation": status,
        "confidence": confidence,
        "priority": priority,
        "icp_fit_score": str(score),
        "disqualifier_reason": "; ".join(reasons_reject),
        "review_reason": "; ".join(reasons_review),
    }


def run(
    input_csv: str | Path,
    output_csv: str | Path,
    icp_profile: str | None = None,
    icp_brief_path: str | Path | None = None,
) -> None:
    icp_brief = load_yaml(resolve_icp_brief_path(icp_profile=icp_profile, icp_brief_path=icp_brief_path))
    disqualifiers = load_yaml(REPO_ROOT / "config" / "disqualifiers.yaml")

    rows = read_csv_rows(input_csv)
    scored_rows = [score_row(row, icp_brief, disqualifiers) for row in rows]
    write_csv_rows(output_csv, OUTPUT_FIELDS, scored_rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Apply ICP fit logic to normalized hotel accounts.")
    parser.add_argument("--input", required=True, help="Path to normalized_accounts.csv")
    parser.add_argument("--output", required=True, help="Path to accounts_scored.csv")
    parser.add_argument("--icp-profile", default="bratislava", help="Named ICP profile from config/icp_profiles/, e.g. bratislava, kosice, praha")
    parser.add_argument("--icp-brief-path", help="Optional explicit path to an ICP brief YAML file")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run(args.input, args.output, icp_profile=args.icp_profile, icp_brief_path=args.icp_brief_path)


if __name__ == "__main__":
    main()
