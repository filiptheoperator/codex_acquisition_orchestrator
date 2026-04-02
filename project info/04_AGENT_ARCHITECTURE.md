# AGENT ARCHITECTURE

## Overview
Aktuálna architektúra:
- 1 orchestrator
- 5 core agentov

## 1. Orchestrator
Súbor:
- `orchestrator/run_demo.py`

Úloha:
- spúšťa pipeline v správnom poradí
- odovzdáva artefakty medzi stage-mi
- zapisuje `run_summary.json`
- nesie zvolený `icp_profile`

## 2. Source Ingest Agent
Súbor:
- `agents/source_ingest.py`

Úloha:
- normalizuje raw zdroje do interného CSV kontraktu
- zachováva source provenance

Výstup:
- `data/normalized/normalized_accounts.csv`

## 3. ICP Filter Agent
Súbor:
- `agents/icp_filter.py`

Úloha:
- aplikuje ICP profil
- klasifikuje `Keep / Review / Reject`
- nastavuje status recommendation, confidence a priority

Výstup:
- `accounts_scored.csv`

## 4. Research Notes Agent
Súbor:
- `agents/research_notes.py`

Úloha:
- dopĺňa property notes a research notes
- zachováva auditovateľný account context

Výstup:
- `accounts_enriched_for_review.csv`

## 5. Review Prep Agent
Súbor:
- `agents/review_prep.py`

Úloha:
- pripraví review CSV a workbook pre manuálne potvrdenie

Výstupy:
- `review_sheet.csv`
- `review_workbook.xlsx`

## 6. ClickUp Export Agent
Súbor:
- `agents/clickup_export.py`
- helper `scripts/build_full_clickup_export.py`

Úloha:
- validuje reviewed input
- vytvára batch exporty aj final full ranked export

Výstupy:
- `CLICKUP_IMPORT_BATCH_*_FINAL.csv`
- `CLICKUP_IMPORT_FULL_<COUNTRY>_<REGION>_<DATE>.csv`

## Build philosophy
Žiadny Apollo agent.
Žiadny Contact QA agent.
Žiadny enrichment megastage.

Kým nebude potrebná ďalšia roadmap fáza, držíme tento core oblúk:
`raw -> ingest -> icp -> research notes -> review -> clickup export`
