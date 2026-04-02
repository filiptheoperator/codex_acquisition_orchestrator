#!/usr/bin/env bash

set -euo pipefail

if [ "$#" -lt 3 ]; then
  echo "Usage: scripts/run_new_dataset.sh <raw_input_csv> <source_label> <run_name> [icp_profile]"
  exit 1
fi

RAW_INPUT="$1"
SOURCE_LABEL="$2"
RUN_NAME="$3"
ICP_PROFILE="${4:-bratislava}"
PROFILED_RUN_NAME="${RUN_NAME}_${ICP_PROFILE}"

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

NORMALIZED_OUTPUT="$REPO_ROOT/data/normalized/normalized_accounts.csv"
INGEST_METADATA="$REPO_ROOT/runs/${RUN_NAME}_ingest/run_metadata.json"
REVIEWED_OUTPUT="$REPO_ROOT/data/review/reviewed_accounts.csv"
FINAL_EXPORT_DIR="$REPO_ROOT/runs/${PROFILED_RUN_NAME}_export"

echo "Using ICP profile: $ICP_PROFILE"

python3 "$REPO_ROOT/agents/source_ingest.py" \
  --input "$RAW_INPUT" \
  --output "$NORMALIZED_OUTPUT" \
  --metadata-output "$INGEST_METADATA" \
  --source-label "$SOURCE_LABEL"

python3 "$REPO_ROOT/orchestrator/run_demo.py" \
  --input "$NORMALIZED_OUTPUT" \
  --run-name "$PROFILED_RUN_NAME" \
  --icp-profile "$ICP_PROFILE"

python3 "$REPO_ROOT/scripts/make_reviewed_sample.py" \
  --input "$REPO_ROOT/runs/${PROFILED_RUN_NAME}/review/review_sheet.csv" \
  --output "$REVIEWED_OUTPUT"

python3 "$REPO_ROOT/scripts/build_full_clickup_export.py" \
  --input "$REVIEWED_OUTPUT" \
  --output-dir "$FINAL_EXPORT_DIR"

echo "Done."
echo "Final export directory: $FINAL_EXPORT_DIR"
echo "Review run directory: $REPO_ROOT/runs/${PROFILED_RUN_NAME}"
