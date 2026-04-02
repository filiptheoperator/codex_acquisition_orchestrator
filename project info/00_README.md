# Codex Acquisition Orchestrator Pack

Tento balík je interná dokumentačná vrstva pre aktuálny stav projektu.

## Aktuálny scope
Projekt je zámerne zredukovaný na prvú funkčnú fázu:
- source ingest
- ICP filtering
- research notes
- review prep
- final full ranked ClickUp export

Apollo, contact QA a ďalšie downstream vrstvy aktuálne nie sú súčasťou aktívneho scope.

## Kde sa nachádzame
Repo dnes podporuje:
- explicitný výber ICP profilu
- review-first workflow
- finálny full ranked ClickUp export
- auto-naming exportu podľa krajiny, regiónu a dátumu

## Aktívne ICP profily
- `bratislava`
- `kosice`
- `praha`

## Kritické pravidlo
Lead list nikdy automaticky neprepína ICP.
Pred každým runom treba vedome zvoliť ICP profil.

## Najdôležitejšie súbory
- `README.md`
- `config/icp_brief.yaml`
- `config/icp_profiles/*.yaml`
- `config/disqualifiers.yaml`
- `config/clickup_schema.yaml`
- `agents/*.py`
- `orchestrator/run_demo.py`
- `scripts/run_new_dataset.sh`

## Použitie balíka
1. Najprv si prečítaj tento priečinok.
2. Potom sa riaď `08_SOP_BUILD_ORDER.md`.
3. Na spúšťanie používaj príkazy z `09_COMMAND_PROMPTS.md`.
4. Po každej väčšej zmene aktualizuj repo aj dokumentáciu.
