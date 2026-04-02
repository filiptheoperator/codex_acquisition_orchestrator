# PROJECT STATUS

## Current state
Projekt je aktuálne stabilizovaný na first-phase acquisition workflow.

Aktívny scope:
- source ingest
- ICP filtering
- research notes
- review prep
- final full ranked ClickUp export

Neaktívny scope:
- Apollo prep
- contact QA
- downstream sales workflow

## Current pipeline
`raw input -> normalized accounts -> ICP scoring -> research notes -> review sheet -> reviewed CSV -> final ClickUp export`

## Core agents
- `agents/source_ingest.py`
- `agents/icp_filter.py`
- `agents/research_notes.py`
- `agents/review_prep.py`
- `agents/clickup_export.py`

## Orchestration
- `orchestrator/run_demo.py`
- `scripts/run_new_dataset.sh`
- `scripts/make_reviewed_sample.py`
- `scripts/build_full_clickup_export.py`

## ICP model
Aktívne named ICP profily:
- `bratislava`
- `kosice`
- `praha`

Pravidlo:
- ICP sa nikdy neprepína automaticky z input datasetu
- pred každým runom treba explicitne zvoliť profil
- operating model je `1 file = 1 run = 1 ICP profile`

## Raw file naming
Premenovanie raw súborov nie je povinné.

Odporúčaný naming pattern:
- `<country>_<region_or_city>_<source>_<date>.csv`

Príklad:
- `sk_bratislava_google_places_2026-04-03.csv`

Toto odporúčanie zlepšuje orientáciu, ale workflow funguje aj s pôvodným názvom súboru.

## Export behavior
Default output je full ranked export.

Auto-generated názov exportu obsahuje:
- krajinu
- región / city
- dátum

Príklad:
- `CLICKUP_IMPORT_FULL_SLOVAKIA_BRATISLAVA_2026-04-02.csv`

## Default commands
Default helper:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run
```

Košice:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run kosice
```

Praha:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run praha
```

## Release rule
Každý nový dataset alebo release sa spracováva samostatne:
- jeden raw file
- jeden run name
- jeden ICP profil
- jeden vlastný export priečinok

## Documentation sources
Primary operator guide:
- `README.md`

Internal project memory:
- `project info/*.md`

## Working discipline
Najdôležitejšie pravidlo:
chat je dočasný, repo je pamäť.

Po každej významnej zmene treba zvážiť update:
- `README.md`
- `PROJECT_STATUS.md`
- `project info/*.md`
- `config/*.yaml`
- `tests/*`

## Verification
Naposledy overené cez core suite:
```bash
python3 -m unittest tests.test_source_ingest tests.test_icp_filter tests.test_research_notes tests.test_review_prep tests.test_clickup_export tests.test_make_reviewed_sample tests.test_build_full_clickup_export tests.test_run_demo
```

Výsledok:
- `Ran 22 tests ... OK`

## Repository sync status
- Git repository initialized locally on `2026-04-03`
- GitHub remote connected to `filiptheoperator/codex_acquisition_orchestrator`
- Branch `main` is the active synced baseline
- Local archive backup was created before the initial GitHub push
