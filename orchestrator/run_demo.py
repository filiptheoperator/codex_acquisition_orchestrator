from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agents.clickup_export import run as run_clickup_export
from agents.icp_filter import run as run_icp_filter
from agents.research_notes import run as run_research_notes
from agents.review_prep import run as run_review_prep
from shared.io_utils import read_csv_rows


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _build_run_dir(output_root: str | Path, run_name: str | None) -> Path:
    suffix = run_name or _utc_timestamp()
    run_dir = Path(output_root) / suffix
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def _write_summary(path: Path, summary: dict) -> None:
    with path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=True)


def _count_fit_classes(path: Path) -> dict[str, int]:
    counts = {"Keep": 0, "Review": 0, "Reject": 0}
    for row in read_csv_rows(path):
        fit_class = row.get("fit_class", "")
        if fit_class in counts:
            counts[fit_class] += 1
    return counts


def _count_export_rows(export_dir: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for csv_path in sorted(export_dir.glob("CLICKUP_IMPORT_BATCH_*_FINAL.csv")):
        counts[csv_path.name] = len(read_csv_rows(csv_path))
    return counts


def run(
    normalized_input: str | Path,
    output_root: str | Path,
    reviewed_input: str | Path | None = None,
    run_name: str | None = None,
    icp_profile: str = "bratislava",
) -> dict:
    run_dir = _build_run_dir(output_root, run_name)
    normalized_dir = run_dir / "normalized"
    review_dir = run_dir / "review"
    export_dir = run_dir / "exports"

    normalized_dir.mkdir(parents=True, exist_ok=True)
    review_dir.mkdir(parents=True, exist_ok=True)
    export_dir.mkdir(parents=True, exist_ok=True)

    scored_csv = normalized_dir / "accounts_scored.csv"
    enriched_csv = normalized_dir / "accounts_enriched_for_review.csv"
    review_csv = review_dir / "review_sheet.csv"
    review_workbook = review_dir / "review_workbook.xlsx"

    run_icp_filter(normalized_input, scored_csv, icp_profile=icp_profile)
    run_research_notes(scored_csv, enriched_csv)
    run_review_prep(enriched_csv, review_csv, review_workbook)

    summary = {
        "run_dir": str(run_dir),
        "normalized_input": str(Path(normalized_input)),
        "icp_profile": icp_profile,
        "artifacts": {
            "accounts_scored_csv": str(scored_csv),
            "accounts_enriched_csv": str(enriched_csv),
            "review_sheet_csv": str(review_csv),
            "review_workbook_xlsx": str(review_workbook),
        },
        "fit_class_counts": _count_fit_classes(scored_csv),
        "export_triggered": False,
        "export_counts": {},
    }

    if reviewed_input:
        written_files = run_clickup_export(reviewed_input, export_dir)
        summary["export_triggered"] = True
        summary["artifacts"]["clickup_exports"] = [str(path) for path in written_files]
        summary["reviewed_input"] = str(Path(reviewed_input))
        summary["export_counts"] = _count_export_rows(export_dir)

    _write_summary(run_dir / "run_summary.json", summary)
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the minimal demo pipeline with manual review preserved.")
    parser.add_argument("--input", required=True, help="Path to normalized_accounts.csv")
    parser.add_argument("--output-root", default=str(REPO_ROOT / "runs"), help="Directory where run artifacts should be stored")
    parser.add_argument("--reviewed-input", help="Optional reviewed CSV to convert into ClickUp batch exports")
    parser.add_argument("--run-name", help="Optional folder name for this run")
    parser.add_argument("--icp-profile", default="bratislava", help="Named ICP profile from config/icp_profiles/, e.g. bratislava, kosice, praha")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    summary = run(
        normalized_input=args.input,
        output_root=args.output_root,
        reviewed_input=args.reviewed_input,
        run_name=args.run_name,
        icp_profile=args.icp_profile,
    )
    print(f"Using ICP profile: {args.icp_profile}")
    print(json.dumps(summary, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
