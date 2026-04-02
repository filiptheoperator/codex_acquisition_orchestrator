# Codex manuál pre začiatočníka

## Čo tento projekt dnes robí
Tento projekt berie hotel lead list a prevedie ho cez:
1. normalizáciu
2. ICP filter
3. research notes
4. review sheet
5. finálny ClickUp export

To je všetko.
Nerobíme dnes Apollo ani contact QA.

## Ako sa na to pozerať
Nejde o chatový systém.
Ide o repozitár s pravidlami v súboroch.

## Najjednoduchší pracovný postup
1. vlož raw CSV do `data/raw/`
2. zvoľ správny ICP profil
3. spusti helper script
4. skontroluj review výstupy
5. vytvor reviewed CSV
6. vytvor finálny export

## Najdôležitejšie pravidlo o ICP
Ak je dataset z iného regiónu, systém sa sám neprepne.
Ty musíš vybrať správny profil.

Príklady:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run bratislava
```

```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run kosice
```

```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run praha
```

## Najdôležitejšie pravidlo o repozitári
Keď sa niečo zmení, zapíš to do súborov.
Nech dôležité rozhodnutia neostanú iba v chate.
