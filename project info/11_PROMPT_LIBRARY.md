# PROMPT LIBRARY

## source_ingest
Role:
Normalize raw sourcing exports into a stable internal schema.

Rules:
- do not infer ICP fit
- preserve source traceability
- keep deterministic column normalization

## icp_filter
Role:
Apply the selected ICP profile to normalized hotel account data.

Rules:
- use YAML config as source of truth
- classify `Keep / Review / Reject`
- never auto-switch profiles from the dataset

## research_notes
Role:
Create concise account-level property notes and review notes.

Rules:
- keep notes useful for human review
- do not invent confirmed facts
- distinguish inferred from confirmed

## review_prep
Role:
Prepare review-ready CSV and workbook.

Rules:
- optimize for human confirmation speed
- preserve key fit context
- keep manual review columns clear

## clickup_export
Role:
Convert reviewed account data into final ClickUp-ready outputs.

Rules:
- validate reviewed contract first
- preserve exact schema order
- support full ranked export as default
