# TOOLING AND REPO ARCHITECTURE

## Primary platform
Codex

## Current repository structure
```text
codex_acquisition_orchestrator/
  README.md
  /config
    icp_brief.yaml
    disqualifiers.yaml
    clickup_schema.yaml
    batch_rules.yaml
    review_contract.yaml
    /icp_profiles
      bratislava.yaml
      kosice.yaml
      praha.yaml
  /data
    /raw
    /normalized
    /review
  /agents
    source_ingest.py
    icp_filter.py
    research_notes.py
    review_prep.py
    clickup_export.py
  /orchestrator
    run_demo.py
  /scripts
    run_new_dataset.sh
    make_reviewed_sample.py
    build_full_clickup_export.py
  /tests
  /runs
  /project info
```

## Current operating files
- `README.md` = primary operator guide
- `project info/*.md` = internal project memory and SOP layer
- `config/*.yaml` = rules
- `tests/*` = behavioral guardrails

## Logging
Každý run má mať aspoň:
- run artefakty v `runs/<run_name>/`
- `run_summary.json`

## Repo discipline
Tento projekt má byť priebežne zapisovaný do repa.
Platí:
- chat nie je pamäť
- repo je pamäť
- dôležité rozhodnutie musí skončiť v súbore
