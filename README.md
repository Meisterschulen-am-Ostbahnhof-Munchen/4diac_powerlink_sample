# 4diac_powerlink_sample

4diac-Beispiel: POWERLINK mit B&R X20.

**Stand:** noch nicht auf Hardware getestet. Die Werte unten sind teils Annahmen.

## Aufbau

- POWERLINK-Manager (MN): FORTE unter Linux, Ethernet-Adapter `enx00e04c3c06c8`
- Buskoppler B&R X20BC0083 mit
  - X20DI9371 (12 digitale Eingänge)
  - X20DO9322 (12 digitale Ausgänge)

Funktion: DI01–DI12 werden alle 10 ms auf DO01–DO12 gespiegelt.

Die X20-Bausteine liefern ihre Werte nur auf `REQ`, ein Ereignis bei Änderung gibt es nicht.
Deshalb fragt `E_CYCLE` zyklisch ab.

## Projekt

- `test/FBs/powerlink/PLK_DI_DO.SUB`: die Logik, ohne Plattformbezug
  - `POWERLINK_MN` → `X20DI9371` → `X20DO9322` (INIT-Kette), danach `E_CYCLE`
  - `MN.INIT` bleibt offen und wird vom `E_TRIG` (EInit) der Resource ausgelöst
- `test/FBs/Ventilsteuerung/Ventilsteuerung.SUB`: Instanz von `PLK_DI_DO` mit den Parametern für FORTE unter Linux
- `test/sys/test.sys`: Gerät `FORTE_PC` und Resource, darin `Control` (Typ `Ventilsteuerung`)

Für eine andere Plattform (geplant: logiBUS) ändern sich nur Gerät, Resource,
`DEV_NAME` und die Pfade. `PLK_DI_DO` bleibt gleich.

## Parameter (in `Ventilsteuerung.SUB`, `MGR_ID` in `test.sys`)

| Parameter | Wert | Stand |
|---|---|---|
| `DEV_NAME` | `'enx00e04c3c06c8'` | Adapter am Test-PC |
| `CDC_CFG` | `'mnobd.cdc'` | Annahme: im Arbeitsordner von FORTE |
| `APP_CFG` | `'xap.xml'` | Annahme: im Arbeitsordner von FORTE |
| `CNID` | `1` | Annahme, kommt aus openCONFIGURATOR |
| `MODID_DI` / `MODID_DO` | `0` / `1` | Annahme: Module ab 0 gezählt, noch zu prüfen an `xap.xml` |
| `DT` | `T#10ms` | Abfragezyklus, nicht kürzer als der Buszyklus (0x1006 in `mnobd.cdc`, geplant 10 ms) |
| `MGR_ID` | `"localhost:61499"` (WSTRING) | Annahme, an die Adresse des Linux-PCs anpassen |

`mnobd.cdc` und `xap.xml` erzeugt openCONFIGURATOR aus den XDD-Dateien von
B&R (ModXDD-Paket). Sie liegen noch nicht bei.

## Voraussetzungen

- FORTE mit POWERLINK-Modul (openPOWERLINK), unter Linux
- Bibliothek `powerlink-3.0.0` (liegt in `.lib`)
- Auf logiBUS noch nicht unterstützt (geplant)
