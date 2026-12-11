# openCONFIGURATOR-Projekt

Erzeugt `mnobd.cdc` und `xap.xml` für das POWERLINK-Beispiel. Getestet am 10.12.2026 mit FORTE
unter Linux: alle 12 Eingänge des X20DI9371 schalten den passenden Ausgang des X20DO9322.

| Knoten | Gerät | Hinweis |
|---|---|---|
| 240 | FORTE als MN | Zykluszeit 10 ms (0x1006 = 10000) |
| 1 | X20BC0083 | Knotenschalter auf `01` |
| | X20PS9402 | Steckplatz 1, Adresse 1 (0x2100) |
| | X20DI9371 | Steckplatz 2, Adresse 2 (0x2101) |
| | X20DO9322 | Steckplatz 3, Adresse 3 (0x2102) |

In FORTE: `CNID = 1`, `MODID = 0` für X20DI9371 und X20DO9322.

## Fertige Dateien

`output/mnobd.cdc` und `output/xap.xml` sind die getesteten Dateien. Sie gehören in den
Arbeitsordner von FORTE, passend zu `CDC_CFG` und `APP_CFG` am `POWERLINK_MN`.

## Neu erzeugen

1. Das B&R-Paket „POWERLINK modular XDD“ (ModXDD, getestet mit V1.01) herunterladen und entpacken.
   Die B&R-Dateien liegen nicht in diesem Repository.
2. `python3 prepare_xdc.py <Pfad zum Ordner mxdd des Pakets>`
   kopiert die vier XDD-Dateien nach `deviceConfiguration/` und trägt das PDO-Mapping ein.
   Ohne dieses Mapping überträgt der X20BC0083 keine Moduldaten, und `xap.xml` bleibt leer.
3. `openCONFIGURATOR -p plk_x20.xml -o output` (openCONFIGURATOR 2.x, Kommandozeile).

`00000000_POWERLINK_CiA302-4_MN.xdc` ist die MN-Beschreibung aus openPOWERLINK V2.7.3
(BSD-Lizenz, siehe Dateikopf) mit der Zykluszeit 10 ms.

## Fehlersuche

- Koppler ist Operational, aber alle Daten sind 0 und die LEDs `r` an DI/DO bleiben dunkel:
  Elektronikmodule bzw. Busmodule sitzen nicht richtig, der X2X-Link hat keinen Kontakt.
  Module neu stecken.
- Das PDO-Mapping ändert sich nur, wenn `mnobd.cdc` neu erzeugt wird; der MN lädt die
  Konfiguration beim Start in den Koppler.
