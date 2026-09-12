# LEGACY / REFERENCE — Codex Acquisition Orchestrator

> **Status (2026-09-12): LEGACY_DONOR.** This repository is no longer the active end-to-end acquisition architecture for The Hotel Operator / HOTEL AI DISCOVERY.
>
> Active backend codebase: `filiptheoperator/hotel-lead-enrichment-engine`
>
> Business: **The Hotel Operator** — https://thehoteloperator.com/
>
> Current authority model: Google Drive / Google Sheets = business source of truth; GitHub = code source of truth. The statements below about ClickUp being source of truth and Bratislava/Košice/Praha ICP profiles are **historical implementation assumptions**, not current business architecture.
>
> Reuse this repo only as a donor for deterministic source ingest, ICP/scoring patterns, review workbooks, per-run artifacts, tests and export patterns. Do not start new canonical workflows here.

---

# Codex Acquisition Orchestrator — Historical Baseline

Minimal v1 repository for a Codex-first acquisition pipeline focused on:

- source ingest
- ICP filtering
- research notes
- review prep
- final ClickUp export

## Historical scope

This repository was intentionally kept at the first useful phase:

1. receive raw or normalized hotel account data
2. normalize source columns
3. apply ICP and disqualifier logic
4. preserve and structure notes from source data
5. prepare review artifacts
6. create one final full ranked ClickUp-ready export

## Historical core rules

The following rules describe the old system and are not current HOTEL AI DISCOVERY authority rules:

- ClickUp was treated as the source of truth
- raw data did not go directly into ClickUp
- account-level and contact-level data stayed separate
- inferred data had to be labeled
- human review remained mandatory
- preserve all input leads by default
- full ranked export was the default operating mode
- the operator chose the ICP profile explicitly

Useful rules that remain valid as donor patterns: raw preservation, explicit inference labels, separation of account/contact identity and human review.

## Main folders

- `config/` historical system rules and data contracts
- `data/` staged pipeline inputs and outputs
- `agents/` Python agent modules
- `shared/` common validation and IO helpers
- `tests/` deterministic tests
- `runs/` per-run logs and reports

## Historical workflow

`raw input -> normalized accounts -> ICP scoring -> research notes -> review sheet -> reviewed CSV -> final ClickUp export`

Historical named ICP profiles:

- `bratislava`
- `kosice`
- `praha`

Historical operating model:

`1 file = 1 run = 1 ICP profile`

These city profiles must **not** be ported as the new HOTEL AI DISCOVERY architecture. Any useful scoring/ingest implementation should be generalized and migrated into the active backend under its current data contracts.

## Donor modules worth reviewing

- `agents/source_ingest.py`
- `agents/icp_filter.py`
- `agents/research_notes.py`
- `agents/review_prep.py`
- `agents/clickup_export.py`
- `orchestrator/run_demo.py`
- `scripts/run_new_dataset.sh`
- review workbook/export builders
- deterministic tests in `tests/`

## Migration rule

Do not maintain two parallel acquisition backends.

When a module/pattern is still useful:

1. compare it with current HOTEL AI DISCOVERY contracts;
2. port the minimum useful implementation into `hotel-lead-enrichment-engine`;
3. remove or generalize obsolete ClickUp/city assumptions;
4. add tests in the active backend;
5. record the migration in the PR/commit.

No private Drive IDs, real lead datasets, credentials or community data should be added to this public legacy repository.