# COMMAND PROMPTS

## 1. End-to-end helper
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run
```

Default použije profil `bratislava`.
Používaj to len vtedy, keď dataset naozaj patrí do Bratislava ICP.

## 2. End-to-end helper s ICP profilom
Košice:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run kosice
```

Praha:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run praha
```

Bratislava:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run bratislava
```

Script vždy vypíše:
```text
Using ICP profile: <profil>
```

A run priečinok bude obsahovať profil v názve, napríklad:
- `runs/current_run_kosice/`
- `runs/current_run_kosice_export/`

## 2.1 Final release pattern
Každý nový dataset spracuj ako samostatný release run:

Bratislava release:
```bash
bash scripts/run_new_dataset.sh "data/raw/sk_bratislava_google_places_2026-04-03.csv" google_places release_2026_04_03 bratislava
```

Praha release:
```bash
bash scripts/run_new_dataset.sh "data/raw/cz_praha_google_places_2026-04-03.csv" google_places release_2026_04_03 praha
```

Košice release:
```bash
bash scripts/run_new_dataset.sh "data/raw/sk_kosice_google_places_2026-04-03.csv" google_places release_2026_04_03 kosice
```

Pravidlo:
- nemení sa ICP automaticky
- nemení sa profil podľa názvu súboru
- názov súboru je len pomôcka pre človeka

## 3. Source ingest
```bash
python3 agents/source_ingest.py \
  --input data/raw/raw_hotels.csv \
  --output data/normalized/normalized_accounts.csv \
  --metadata-output runs/source_ingest_run_metadata.json \
  --source-label apify_csv
```

## 4. Orchestrator run
```bash
python3 orchestrator/run_demo.py \
  --input data/normalized/normalized_accounts.csv \
  --run-name current_run \
  --icp-profile bratislava
```

## 5. Reviewed sample
```bash
python3 scripts/make_reviewed_sample.py \
  --input runs/current_run/review/review_sheet.csv \
  --output data/review/reviewed_accounts.csv
```

## 6. Final full ranked export
```bash
python3 scripts/build_full_clickup_export.py \
  --input data/review/reviewed_accounts.csv \
  --output-dir runs/current_run_export
```

## 7. Repo discipline prompt
```text
Pred ďalším build krokom skontroluj, či treba aktualizovať README, project info, config alebo testy, aby dôležité rozhodnutia neostali len v chate.
```
