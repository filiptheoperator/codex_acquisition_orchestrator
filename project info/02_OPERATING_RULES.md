# OPERATING RULES

## 1. Active scope
Tento projekt dnes rieši iba:
- acquisition data normalization
- ICP filtering
- research notes
- review prep
- final ClickUp export

Tento projekt dnes nerieši:
- Apollo prep
- contact QA
- outbound sending
- sales follow-up automation
- delivery workflow

## 2. Governing principles
1. ClickUp = source of truth
2. Raw data nikdy nejde priamo do ClickUp
3. Human review zostáva povinný checkpoint
4. Každý run používa jeden explicitne zvolený ICP profil
5. Lead list nikdy automaticky nemení ICP pravidlá
6. Každý inferred údaj musí byť označený
7. Repo sa musí priebežne aktualizovať

## 3. Status discipline
Aktívne používame iba Target Accounts statusy:
- `New`
- `Researching`
- `Prioritized`
- `Activated`
- `Not a Fit`

## 4. Fit discipline
Povolené fit triedy:
- `Keep`
- `Review`
- `Reject`

## 5. Confidence discipline
Povolené confidence labely:
- `confirmed`
- `inferred`
- `needs_review`

## 6. ICP discipline
Aktívne profily:
- `bratislava`
- `kosice`
- `praha`

Pravidlo:
- `1 file = 1 run = 1 ICP profile`
- ak pracuješ s iným regiónom, najprv zvoľ správny ICP profil
- ak vhodný profil neexistuje, najprv ho vytvor v `config/icp_profiles/`
- ICP sa nikdy neprepína automaticky podľa obsahu súboru

## 6.1 Raw file discipline
- raw súbory sa spracovávajú po jednom
- raw súbory sa dnes nemajú miešať do jedného combined runu
- premenovanie raw súborov nie je povinné
- odporúčaný naming pattern je `<country>_<region_or_city>_<source>_<date>.csv`

## 7. Repo discipline
Po každej významnej zmene treba aktualizovať aspoň jednu z týchto vrstiev:
- `README.md`
- `project info/*.md`
- `config/*.yaml`
- `agents/*.py`
- `tests/*`

## 8. Anti-patterns
- dôležité rozhodnutie iba v chate
- automatické prepínanie ICP podľa datasetu
- build bez update dokumentácie
- zmena config logiky bez update YAML
- zmena workflowu bez update README
