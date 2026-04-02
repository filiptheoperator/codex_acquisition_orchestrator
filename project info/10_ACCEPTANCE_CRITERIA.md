# ACCEPTANCE CRITERIA

## Current system is acceptable only if:

### Config layer
- ICP pravidlá sú v YAML súboroch
- named ICP profiles fungujú
- disqualifiers sú explicitné
- ClickUp schema je explicitná

### ICP behavior
- systém neprepína ICP automaticky z inputu
- operátor vie profil vybrať explicitne
- run summary a helper output ukazujú použitý profil

### Pipeline
- raw data nikdy neobídu review
- ingest -> icp -> research -> review -> export funguje end-to-end
- review sheet vznikne deterministicky
- finálny export vznikne deterministicky

### Export behavior
- full ranked export je default
- názov exportu obsahuje lokalitu a dátum
- export nepíše stále do rovnakého fixného názvu

### Repo discipline
- dôležité zmeny sú zapísané v repozitári
- dokumentácia sedí s reálnym kódom
- testy pokrývajú core flow

## System is not acceptable if:
- dokumentácia hovorí o neexistujúcom scope
- ICP profily nie sú zmapované
- chat obsahuje dôležité pravidlá, ktoré nie sú v súboroch
- export naming je nejednoznačný
