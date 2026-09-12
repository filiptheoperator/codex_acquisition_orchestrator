# PROJECT STATUS

## Current status — 2026-09-12

**LEGACY_DONOR / SUPERSEDED AS ACTIVE SYSTEM**

This repository is retained only as a technical reference for the current HOTEL AI DISCOVERY backend.

Active backend codebase:
- `filiptheoperator/hotel-lead-enrichment-engine`

Business:
- The Hotel Operator — https://thehoteloperator.com/

Current authority model:
- Google Drive / Sheets = business source of truth
- GitHub = code/config source of truth

The older ClickUp-first architecture and city-specific ICP profiles in this repository are historical and must not be treated as current requirements.

## Reusable donor components

Potentially reusable after review/migration:
- source ingest
- deterministic ICP/filtering patterns
- research-note transformation
- review-prep workbooks
- run metadata/artifacts
- tests
- export-builder patterns

## Historical pipeline

`raw input -> normalized accounts -> ICP scoring -> research notes -> review sheet -> reviewed CSV -> final ClickUp export`

## Historical core agents

- `agents/source_ingest.py`
- `agents/icp_filter.py`
- `agents/research_notes.py`
- `agents/review_prep.py`
- `agents/clickup_export.py`

## Historical orchestration

- `orchestrator/run_demo.py`
- `scripts/run_new_dataset.sh`
- `scripts/make_reviewed_sample.py`
- `scripts/build_full_clickup_export.py`

## Historical ICP model

Named profiles:
- `bratislava`
- `kosice`
- `praha`

Historical rule:
- one file = one run = one explicitly selected city ICP profile

This model is **not** the current HOTEL AI DISCOVERY architecture. The active backend must support the canonical Community / Hotel / Competitor Intelligence domains and config-driven target fit rather than hard-coded city business logic.

## Migration discipline

Do not add new canonical business workflows here.

If code is reused:
1. port the minimum useful pattern into `hotel-lead-enrichment-engine`;
2. align it to the active data contract;
3. add/update tests there;
4. record migration provenance in the active PR.

This repository may remain available for archaeology/reference, but it is not a source of current business truth.