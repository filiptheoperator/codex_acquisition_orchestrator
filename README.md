# Codex Acquisition Orchestrator

Minimal v1 repository for a Codex-first acquisition pipeline focused on:

- source ingest
- ICP filtering
- research notes
- review prep
- final ClickUp export

Quick project snapshot:

- see [PROJECT_STATUS.md](/Users/aios/Desktop/Codex/codex_acquisition_orchestrator/PROJECT_STATUS.md) for the current scope, workflow, ICP profile model, and default commands

## Current scope

This repository is intentionally kept at the first useful phase:

1. receive raw or normalized hotel account data
2. normalize source columns
3. apply ICP and disqualifier logic
4. preserve and structure notes from source data
5. prepare review artifacts
6. create one final full ranked ClickUp-ready export

## Core rules

- ClickUp is the source of truth
- raw data never goes directly into ClickUp
- account-level and contact-level data stay separate
- inferred data must be labeled
- human review remains mandatory
- preserve all input leads by default
- full ranked export is the default operating mode
- the operator must choose the ICP profile explicitly
- important decisions should be written back into the repository during the project

## Main folders

- `config/` system rules and data contracts
- `data/` staged pipeline inputs and outputs
- `agents/` Python agent modules
- `shared/` common validation and IO helpers
- `tests/` deterministic tests
- `runs/` per-run logs and reports

## Default workflow

Default ICP profile:

- `bratislava`

Available named ICP profiles:

- `bratislava`
- `kosice`
- `praha`

Step 1: normalize raw source data

```bash
python3 agents/source_ingest.py \
  --input data/raw/raw_hotels.csv \
  --output data/normalized/normalized_accounts.csv \
  --metadata-output runs/source_ingest_run_metadata.json \
  --source-label apify_csv
```

Step 2: generate scored accounts and review artifacts

```bash
python3 orchestrator/run_demo.py \
  --input data/normalized/normalized_accounts.csv \
  --run-name current_run \
  --icp-profile bratislava
```

This writes:

- `runs/current_run/normalized/accounts_scored.csv`
- `runs/current_run/normalized/accounts_enriched_for_review.csv`
- `runs/current_run/review/review_sheet.csv`
- `runs/current_run/review/review_workbook.xlsx`
- `runs/current_run/run_summary.json`

Step 3: create reviewed CSV

```bash
python3 scripts/make_reviewed_sample.py \
  --input runs/current_run/review/review_sheet.csv \
  --output data/review/reviewed_accounts.csv
```

Step 4: build the final full ranked export

```bash
python3 scripts/build_full_clickup_export.py \
  --input data/review/reviewed_accounts.csv \
  --output runs/current_run_export/CLICKUP_IMPORT_FULL_ALL_LEADS_RANKED.csv
```

## One-command helper

```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run
```

This helper uses the same four-step flow and stops at the final ClickUp export.

If you want a different region, choose the ICP profile explicitly:

```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run kosice
```

Important:

- the system does not switch ICP automatically from the lead list
- one run should use one explicitly chosen ICP profile
- if you upload Prague leads but keep `bratislava`, the rows will still be scored against Bratislava rules

## Final operating decision

The working model for new datasets is:

- `1 file = 1 run = 1 ICP profile`
- raw files are processed one by one, not merged into one combined run
- ICP is chosen explicitly by the operator for each file
- ICP does not change automatically based on the file contents

Raw file renaming is not required.
You can keep original source filenames.

Recommended naming pattern for easier orientation:

- `<country>_<region_or_city>_<source>_<date>.csv`

Example:

- `sk_bratislava_google_places_2026-04-03.csv`

## Recommended release flow

For every new release or new dataset:

1. place one raw file into `data/raw/`
2. decide the correct ICP profile
3. run the one-command helper
4. review the generated artifacts
5. keep that dataset as its own run and export set

## Repository discipline

This project should be updated continuously while we work on it.

- important workflow decisions should not remain only in chat
- if the scope changes, update `README.md` and `project info/*.md`
- if ICP logic changes, update `config/icp_profiles/*.yaml`
- if command usage changes, update the relevant scripts and docs

## Release status

Current repository remote:

- [filiptheoperator/codex_acquisition_orchestrator](https://github.com/filiptheoperator/codex_acquisition_orchestrator)

Current release baseline:

- local git repository initialized on `2026-04-03`
- initial project snapshot committed to `main`
- local archive backup created before GitHub sync

Recommended operator habit:

- create a backup before larger structural changes
- push the updated `main` branch after each meaningful release checkpoint
- use [docs/RELEASE_CHECKLIST.md](/Users/aios/Desktop/Codex/codex_acquisition_orchestrator/docs/RELEASE_CHECKLIST.md) before each release sync
