# CLICKUP MAPPING

## Source of truth
ClickUp zostáva source of truth pre account stav.

## Aktívny cieľový výstup
Aktuálny cieľ projektu je:
- finálny full ranked ClickUp export

Batch exporty sú stále podporované agentom, ale hlavný operating default je full ranked export.

## Import columns
Presná schéma je v:
- `config/clickup_schema.yaml`

Medzi kľúčové polia patria:
- `Account Name`
- `Country`
- `Region / City`
- `Website`
- `Hotel Type`
- `Room Count`
- `Star Rating`
- `ICP Fit Score`
- `Priority`
- `Owner`
- `Property Notes`
- `Research Notes`
- `Status`

## Status model
Povolené statusy:
- `New`
- `Researching`
- `Prioritized`
- `Activated`
- `Not a Fit`

## Owner rule
Default owner je definovaný v schéme.

## Export naming
Auto-generated full export sa menuje podľa:
- dominant country
- dominant region/city
- current date

Príklad:
`CLICKUP_IMPORT_FULL_SLOVAKIA_BRATISLAVA_2026-04-02.csv`

## Príkaz
```bash
python3 scripts/build_full_clickup_export.py \
  --input data/review/reviewed_accounts.csv \
  --output-dir runs/current_run_export
```
