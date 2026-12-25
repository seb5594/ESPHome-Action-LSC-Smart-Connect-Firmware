# LSC Smart Connect / Battletron / Eurodomest: fertige Firmware

[English](README.md)

Flashbare ESPHome-Firmware für die Smart-Home-Geräte von Action (LSC Smart Connect, Battletron, Eurodomest) mit
Beken-Chip (BK7231N, BK7231T, BK7238) oder Realtek-Chip (RTL8710BN). Eine Datei pro Gerät, **alle Sprachen in
derselben Datei**, ohne Konto und ohne Cloud. Nichts Persönliches ist eingebaut: Das WLAN richtest du am Gerät
selbst ein.

## Download

Jedes Gerät hat ein eigenes Release (siehe die Tabelle am Ende), benannt `<Artikelnummer>-<Produktname>`. Die
Artikelnummer steht auf der Verpackung und auf dem Typenschild, z. B. `3202087`. Ein Release enthält nur die Dateien
der neuesten Version dieses Geräts. Die Dateien heißen

`<Chip>-<Artikelnummer>-action-<Produktname>-esphome-firmware-<Version>-by-seb5594.<was es ist>`

z. B. `bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2`. Ein Update eines Geräts ersetzt die Dateien der älteren Version.

## Welche Datei wofür

| Datei endet auf | Was es ist | Zum |
|---|---|---|
| `.esphome-ota.uf2` | UF2-Paket, alle Chips | Flashen per UART mit **ltchiptool**, oder per WLAN auf einem Gerät, das schon ESPHome nutzt (Weboberfläche, „OTA Update“) |
| `.app-partition-0x11000.bin` | Nur Beken: App-Partition für Flash-Adresse `0x11000` | Flashen per UART mit **bk7231tools** oder ltchiptool |
| `.openbeken-ota.rbl` | Nur Beken: OTA-Paket | OTA-Seite von **OpenBeken** |
| `.tuya-cloudcutter-ota.ug.bin` | Nur Beken: OTA-Paket im Tuya-Format | **tuya-cloudcutter** auf einem Gerät mit der Original-Tuya-Firmware |
| `.app-partition-0xb000.bin` | Nur RTL8710BN: OTA-1-Image für Flash-Adresse `0xB000` | Flashen per UART mit ltchiptool |

Im Zweifel nimm die `.esphome-ota.uf2`.

## Flashen

Die Beispiele nutzen `bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594` (ein BK7231N-Gerät) und einen USB-Seriell-Adapter an `COM3` (Linux:
`/dev/ttyUSB0`).

**UART, der einfache Weg** (alle Chips):

```bash
pip install ltchiptool
ltchiptool flash write -d COM3 bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2
```

ltchiptool liest Chip und Adressen aus der Datei und sagt dir, wann du den Chip neu starten sollst (kurz
stromlos machen oder CEN kurz auf GND ziehen).

**UART, die Partition bei 0x11000** (Beken):

```bash
pip install bk7231tools
bk7231tools write_flash -d COM3 -s 0x11000 bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.app-partition-0x11000.bin
# oder
ltchiptool flash write -d COM3 -f beken-7231n -s 0x11000 bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.app-partition-0x11000.bin
```

Die Familie ist `beken-7231n`, `beken-7231t` oder `beken-7238` (siehe die Tabelle unten). Der Bootloader bleibt
unberührt; die Option `-B` von bk7231tools nicht benutzen.

**UART, RTL8710BN** (die Sirene):

```bash
ltchiptool flash write -d COM3 rtl8710bn-970772-action-lsc-smart-connect-siren-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2
```

**Per WLAN, Gerät mit ESPHome:** `http://<Adresse des Geräts>/` öffnen, unter „OTA Update“ die
`.esphome-ota.uf2` wählen und hochladen.

**Per WLAN, Original-Tuya-Firmware:** die `.tuya-cloudcutter-ota.ug.bin` in den Ordner `custom-firmware` von
[tuya-cloudcutter](https://github.com/tuya-cloudcutter/tuya-cloudcutter) kopieren, `./run_cloudcutter.sh` starten,
dein Gerät und „Flash 3rd Party Firmware“ wählen. Funktioniert bei vielen Geräten, nicht bei allen.

**Per WLAN, OpenBeken:** die OTA-Update-Seite der OpenBeken-Weboberfläche öffnen (die Bezeichnung unterscheidet
sich je nach Version), die `.openbeken-ota.rbl` wählen und das Update starten.

## Nach dem Flashen

1. Dem WLAN-Hotspot `lsc-<Name>-<MAC>-fallback` beitreten (Passwort `ESPHome1337`) und dein Netzwerk wählen.
2. Home Assistant findet das Gerät von selbst.
3. Unter **Firmware Language** wählst du die Sprache der Namen. Die Entitäts-IDs bleiben immer englisch; das
   Gerät startet neu und zeigt die Namen in der gewählten Sprache.

## Updates

Die Geräte melden sich nie von selbst bei einem Server, deshalb suchen sie auch nicht nach Updates. Der neueste Build
eines Geräts liegt immer in seinem Release: die `.esphome-ota.uf2` herunterladen, die Weboberfläche des Geräts öffnen
und unter „OTA Update“ hochladen. Deine WLAN-Einstellungen bleiben. Welche Version läuft, steht auf der
Weboberfläche und in Home Assistant (Geräteseite, „Firmware“).

Die [`manifest.json`]({manifest_url}) nennt Version, Datei und MD5 jedes Geräts. Die Action Smart-Home Custom Firmware
liest sie, um die Firmware des erkannten Geräts zu installieren, darin ist nichts zum Flashen.
