# ICP BRIEF

## Primary ICP logic
Independent 3–4 star hotels.

## Current size logic
- room count min: `20`
- room count max: `100`
- missing room count môže ísť do review flow

## Property logic
Preferované typy:
- hotel
- city hotel
- boutique hotel
- business hotel
- leisure hotel
- residence hotel

Review-only typy:
- apartment hotel
- boutique apartments
- residence-heavy property
- penzion
- event-heavy mixed property

## Geography model
Aktuálne sa ICP neudržiava iba v jednom súbore.
Používame named profiles:
- `config/icp_profiles/bratislava.yaml`
- `config/icp_profiles/kosice.yaml`
- `config/icp_profiles/praha.yaml`

`config/icp_brief.yaml` je kompatibilný default pre Bratislavu.

## Dôležité pravidlo
Systém ICP profil neprepína automaticky.
Operátor ho vyberá explicitne pri rune.

Finálne operating pravidlo:
- `1 file = 1 run = 1 ICP profile`

## Príklady
Bratislava:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run bratislava
```

Košice:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run kosice
```

Praha:
```bash
bash scripts/run_new_dataset.sh "data/raw/YOUR_FILE.csv" apify_google_places current_run praha
```

## Ak dataset príde z nového regiónu
1. Nepúšťaj ho cez nesprávny profil.
2. Najprv vyber existujúci vhodný profil.
3. Ak neexistuje, vytvor nový profil v `config/icp_profiles/`.

## Názvy raw súborov
Premenovanie nie je povinné.

Odporúčané je však používať názvy typu:
- `sk_bratislava_google_places_2026-04-03.csv`
- `cz_praha_google_places_2026-04-03.csv`
