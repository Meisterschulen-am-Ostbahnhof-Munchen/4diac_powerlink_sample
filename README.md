# 4diac_powerlink_sample

4diac-Beispiel: POWERLINK mit B&R X20.

**Stand:** Auf Hardware getestet mit einer Kette wie in `PLK_DI_DO`: MN und
Buskoppler (CN 1) erreichen NMT Operational, alle 12 Eingänge schalten ihren
Ausgang. Dieses Projekt selbst wurde noch nicht aus der IDE geladen.

## Aufbau

- POWERLINK-Manager (MN): FORTE unter Linux, Knoten-ID 240, Ethernet-Adapter `enx00e04c3c06c8`
- Buszyklus 10 ms (0x1006 = 10000 µs)
- Steckplätze in dieser Reihenfolge:
  1. X20BC0083, Buskoppler (Knotenschalter 01 = CN 1)
  2. X20PS9402, Einspeisung
  3. X20DI9371 (12 digitale Eingänge)
  4. X20DO9322 (12 digitale Ausgänge)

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
| `DEV_NAME` | `'enx00e04c3c06c8'` | Adapter am Test-PC; auf anderen PCs den Namen der Schnittstelle eintragen, ein Teil des Namens genügt |
| `CDC_CFG` | `'mnobd.cdc'` | Datei neben `forte` |
| `APP_CFG` | `'xap.xml'` | Datei neben `forte` |
| `CNID` | `1` | Knotenschalter 01 am X20BC0083 |
| `MODID_DI` / `MODID_DO` | `0` / `0` | auf Hardware bestätigt; jedes Modul ab 0, die Einspeisung zählt nicht |
| `DT` | `T#10ms` | Abfragezyklus, nicht kürzer als der Buszyklus (10 ms); auch z. B. 100 ms möglich |
| `MGR_ID` | `"localhost:61499"` (WSTRING) | Gehört zum Gerät `FORTE_PC`, nicht zu den POWERLINK-Bausteinen; an die Adresse des Linux-PCs anpassen |

## `mnobd.cdc` und `xap.xml`

Die getesteten Dateien liegen in `Ventilsteuerung/openCONFIGURATOR/output/` und
gehören in den Arbeitsordner von FORTE. Wie man sie mit openCONFIGURATOR 2.2.1
neu erzeugt, steht in `Ventilsteuerung/openCONFIGURATOR/README.md`.

Wichtig: Die XDDs der B&R-Module legen standardmäßig nichts auf PDOs. Das Skript
`prepare_xdc.py` setzt deshalb in der XDC des X20BC0083:

- `1A00/1 = 0x00180000001E2101` (Eingangsabbild X20DI9371, 24 Bit)
- `1600/1 = 0x0010000000202102` (Ausgangsabbild X20DO9322, 16 Bit)

Ohne diese Einträge bleibt `xap.xml` leer.

## Voraussetzungen

- FORTE mit POWERLINK-Modul (openPOWERLINK), unter Linux
- Kanal 12 (DI12/DO12) braucht einen FORTE-Stand mit der Korrektur aus
  eclipse-4diac/4diac-forte#1258 (im Fork #93). Ältere Stände lassen den letzten Kanal jedes Moduls aus.
- FORTE braucht keine root-Rechte, aber diese Capabilities:

  ```sh
  sudo setcap cap_net_raw,cap_net_admin,cap_sys_nice+ep ./forte
  ```

  Nach jedem Neubau oder Kopieren von `forte` wiederholen. Die Datei darf nicht
  auf einem Laufwerk mit `nosuid` liegen (z. B. `/tmp`).
- Bibliothek `powerlink-3.0.0` (liegt in `.lib`)
- Auf logiBUS noch nicht unterstützt (geplant)

## Fehlersuche

- Buskoppler ist Operational, aber die r-LEDs der Module bleiben dunkel und alle
  Daten sind 0: Elektronik- oder Busmodule sitzen nicht richtig, es gibt keinen
  X2X-Kontakt. Module neu stecken.
