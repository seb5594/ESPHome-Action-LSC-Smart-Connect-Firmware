# ESPHome Action LSC Smart Connect Firmware

[English](README.md) · **Deutsch**

[ESPHome](https://esphome.io)-Firmware für die Smart-Home-Geräte, die der Discounter [Action](https://www.action.com) als
**LSC Smart Connect**, **LSC Battletron** und **Eurodomest** verkauft: im Grunde alles, was sich mit der App
*LSC Smart Connect* koppeln lässt.

Einmal flashen, danach läuft das Gerät lokal mit Home Assistant. Keine Cloud, keine App, kein Konto, dafür ein paar
Dinge, die die Originalfirmware nicht kann.

<!-- toc:begin -->
[Was du bekommst](#was-du-bekommst) · [Unterstützte Geräte](#unterstützte-geräte) · [Loslegen](#loslegen) · [Einstellungen](#einstellungen) · [Sprache](#sprache) · [Lichtgruppen](#lichtgruppen) · [Sync](#sync) · [Voraussetzungen](#voraussetzungen) · [Hilfe gesucht](#hilfe-gesucht) · [Mehr](#mehr) · [Lizenz](#lizenz)
<!-- toc:end -->

## Was du bekommst

**Lampen und LED-Streifen**
- Die Szenen der LSC-App und die Effekte von ESPHome. Der letzte Effekt kommt beim Einschalten wieder.
- „Music Mode“ bei Streifen mit Mikrofon.
- Streifen mit zusätzlichen weißen LEDs sind ein Licht mit Farb- und Weißmodus, wie in der App.
- [Lichtgruppen](#lichtgruppen) über mehrere Geräte, ohne YAML und ohne Home Assistant.
- [Sync](#sync) mit OpenRGB, Hyperion, LedFx, WLED und der HDMI Sync Box.
- Tasten und Fernbedienungen funktionieren weiter.

**Steckdosen und Steckdosenleisten**
- Ein Schalter je Dose, bei Leisten ein Hauptschalter, dazu Kindersicherung und eine Status-LED, die macht, was du willst.
- Verbrauchsmessung mit Überlastschutz.

**Sirene**
- Acht Alarmtöne, Lautstärke, stiller Alarm, Türklingel, Töne fürs Scharf- und Unscharfschalten und jede
  RTTTL-Melodie aus Home Assistant.

**Alle Geräte**
- Verhalten nach Stromausfall (aus, an, letzter Zustand) und Abschalttimer bei Lampen und Steckdosen.
- Namen in 15 Sprachen, am Gerät wählbar ([Sprache](#sprache)).
- Geht auch ohne Home Assistant: Jedes Gerät hat eine Weboberfläche.

## Unterstützte Geräte

Die Artikelnummer steht auf dem Karton, auf dem Kassenbon und in der Adresse der Produktseite
(`action.com/.../p/3224757/...`). Bei kleinen Änderungen behält Action die Nummer; Dateien mit `.1`, `.2` sind spätere
Ausführungen mit anderer Hardware.

Pins, Quellen, Platinenvarianten und Fotos stehen in [docs/devices.md](docs/devices.md) (englisch), ebenso die
[bekannten Geräte, für die es noch keine Datei gibt](docs/devices.md#known-devices-without-a-device-file).

<!-- devices:begin -->
✓ läuft auf den Geräten des Autors · ○ nach der Vorarbeit anderer geschrieben, mit diesem Projekt noch nicht ausprobiert (Rückmeldung willkommen) · ◐ unfertig. Kleine Nummern: weitere Nummern auf Karton oder Typenschild.

**Lampen und LED-Streifen**

| Artikel | Gerät | Chip |  |
|---|---|---|---|
| [3017060](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3017060%20-%20Eurodomest%20HDMI%20Sync%20Box.yaml) | Eurodomest HDMI-Sync-Box | BK7231N + ESP32 | ✓ |
| [3225765](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225765%20-%20Eurodomest%20HDMI%20Sync%20Box%20%282nd%20generation%29.yaml) | Eurodomest HDMI-Sync-Box (2. Generation) | BK7238 | ○ |
| [3206528](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206528%20-%20Battletron%20Desk%20LED%20Strip%20%283%20m%29.yaml) | LSC Battletron Schreibtisch-LED-Streifen (3 m) | BK7231N | ✓ |
| [3207958](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3207958%20-%20Battletron%20Light%20Bar.yaml) | LSC Battletron Lichtleiste | BK7231N | ✓ |
| [3218223](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218223%20-%20Battletron%20Monitor%20LED%20Strip%20%2890%20cm%29.yaml) | LSC Battletron Monitor-LED-Streifen (90 cm) | BK7231N | ✓ |
| [3202653.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202653.1%20-%20Battletron%20Mousepad%20XXL.yaml) | LSC Battletron Mauspad XXL | BK7231N | ✓ |
| [3225182](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225182%20-%20Aurora%20Desk%20Lamp.yaml) | LSC Smart Connect Aurora-Tischlampe | BK7238 | ○ |
| [3206306](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206306%20-%20Ceiling%20Lamp%201500%20lm.yaml) | LSC Smart Connect Deckenlampe 1500 lm | BK7231N | ○ |
| [3007213.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3007213.2%20-%20Ceiling%20Light.yaml) | LSC Smart Connect Deckenleuchte | BK7231N | ✓ |
| [3224757](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml) | LSC Smart Connect Deckenleuchte Skyscape | BK7238 + Tuya MCU | ✓ |
| [3225458](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225458%20-%20Table%20Lamp.yaml) | LSC Smart Connect Smarte Tischlampe | BK7238 | ○ |
| [3221699](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3221699%20-%20Floor%20Lamp.yaml) | LSC Smart Connect Smarte RGB Stehleuchte | BK7238 | ○ |
| [3218147](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218147%20-%20Frameless%20Ceiling%20Light.yaml) | LSC Smart Connect Rahmenlose Deckenleuchte | BK7231N | ✓ |
| [3004919](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004919%20-%20GU10%20RGBCT%20Bulb.yaml)<br><sub>970706</sub> | LSC Smart Connect GU10-Lampe RGB + CCT | BK7231T | ○ |
| [970719.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/970719.1%20-%20LED%20Bulb%20A60%20RGB%20%2B%20CCT.yaml) | LSC Smart Connect LED-Lampe A60 RGB + CCT | BK7231T | ○ |
| [3000272](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000272%20-%20LED%20Bulb%20White%20Ambiance.yaml)<br><sub>970715, 970716</sub> | LSC Smart Connect LED-Lampe White Ambiance | BK7231T | ○ |
| [3200074](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200074%20-%20LED%20Filament%20Bulb.yaml) | LSC Smart Connect LED-Filamentlampe | BK7231T | ○ |
| [3008407](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3008407%20-%20LED%20Light%20Strip.yaml) | LSC Smart Connect LED-Lichtstreifen | BK7231N | ○ |
| [3000342](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000342%20-%20LED%20Light%20Strip%20RGB%20%2B%20CCT.yaml)<br><sub>970752</sub> | LSC Smart Connect LED-Lichtstreifen RGB + CCT | BK7231T | ○ |
| [3218153](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218153%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED-Streifen (20 m) | BK7231N | ○ |
| [3219270](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3219270%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED-Streifen (20 m) | BK7231N | ○ |
| [3203632.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3203632.1%20-%20LED%20Strip%20%285%20m%29.yaml) | LSC Smart Connect LED-Streifen (5 m) | BK7231N | ○ |
| [3004154](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004154%20-%20Mood%20Light.yaml)<br><sub>970743</sub> | LSC Smart Connect Stimmungslicht | BK7231N | ✓ |
| [3204432](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3204432%20-%20Mood%20Light.yaml) | LSC Smart Connect Stimmungslicht | BK7231N | ○ |
| [3200654.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200654.1%20-%20Neon%20LED%20Strip.yaml) | LSC Smart Connect Neon-LED-Streifen | LN882H | ○ |
| [3003366](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3003366%20-%20Outdoor%20Flood%20Light.yaml) | LSC Smart Connect Außenstrahler mit Bewegungsmelder | BK7231T | ○ |
| [3200719](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200719%20-%20Outdoor%20Flood%20Light%20RGBW.yaml) | LSC Smart Connect Außenstrahler RGBW | BK7231N | ○ |
| [3009188](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3009188%20-%20Outdoor%20Spotlights.yaml) | LSC Smart Connect Außenstrahler (Spots) | BK7231N | ○ |
| [3216802](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3216802%20-%20Panel%20Lights.yaml) | LSC Smart Connect Lichtpaneele | BK7231N | ✓ |
| [2578539](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/2578539%20-%20RGBCT%20Bulb.yaml) | LSC Smart Connect LED-Lampe RGB + CCT | BK7231T | ○ |
| [3225770](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225770%20-%20Smart%20LED%20Strip%20Kit.yaml) | LSC Smart Connect Smarter LED-Streifen (Set) | BK7238 | ○ |
| [3005457](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005457%20-%20Smart%20Outdoor%20LED%20Light%20Strip.yaml) | LSC Smart Connect LED-Lichtstreifen für außen | BK7231N | ○ |
| [3006767](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3006767%20-%20Tunable%20White%20Downlight%20360%20lm.yaml) | LSC Smart Connect Einbaustrahler mit einstellbarem Weißton 360 lm | BK7231T | ○ |
| [3000273](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000273%20-%20Tunable%20White%20E27%201400%20lm.yaml) | LSC Smart Connect E27-Lampe mit einstellbarem Weißton 1400 lm | BK7231T | ○ |
| [3000267](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000267%20-%20Tunable%20White%20GU10%20345%20lm.yaml) | LSC Smart Connect GU10-Lampe mit einstellbarem Weißton 345 lm | BK7231T | ○ |
| [3225769](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225769%20-%20Wall%20Washer%20Light.yaml) | LSC Smart Connect Wandfluter | BK7238 | ✓ |
| [3001702](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001702%20-%20Warm%20White%20Ambiance%20Smart%20Filament%20E14%20470%20lm.yaml) | LSC Smart Connect Filamentlampe E14 Warmweiß 470 lm | BK7231T | ○ |
| [3001686](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001686%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) | LSC Smart Connect Filamentlampe E27 Warmweiß 806 lm | BK7231T | ○ |
| [3001700](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001700%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) | LSC Smart Connect Filamentlampe E27 Warmweiß 806 lm | BK7231T | ○ |
| [3005364](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005364%20-%20WiFi%20Smart%20Outdoor%20Garden%20Lamp.yaml) | LSC Smart Connect Gartenlampe | BK7231T | ○ |
| [3202086](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL-LED-Streifen (10 m) | BK7231N | ○ |
| [3202086.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.2%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL-LED-Streifen (10 m) | BK7231N | ✓ |
| [3202086.3](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL-LED-Streifen (10 m) | BK7231N | ✓ |

**Steckdosen und Steckdosenleisten**

| Artikel | Gerät | Chip |  |
|---|---|---|---|
| [970762](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/970762%20-%20Power%20Plug%202.0.yaml) | LSC Smart Connect Zwischenstecker 2.0 | BK7231T | ○ |
| [3202087.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.2%20-%20Power%20Plug%2020%20A%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Zwischenstecker 20 A mit Verbrauchsmessung | BK7238 | ○ |
| [3211131](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3211131%20-%20Power%20Strip%20%283%20Sockets%20%2B%202%20USB%29.yaml) | LSC Smart Connect Steckdosenleiste (3 Steckdosen + 2 USB) | BK7231N | ✓ |
| [3202887](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202887%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Steckdosenleiste 3680 W | BK7231N | ○ |
| [3202888](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202888%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Steckdosenleiste 3680 W | BK7231N | ○ |
| [2578677](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578677%20-%20Smart%20Plug.yaml)<br><sub>970764</sub> | LSC Smart Connect Smarte Steckdose | BK7231N | ○ |
| [2578685](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml) | LSC Smart Connect Smarte Steckdose | BK7231T / BK7231N | ○ |
| [3202087](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smarte Steckdose mit Verbrauchsmessung | BK7231N | ○ |
| [3202087.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.1%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smarte Steckdose mit Verbrauchsmessung | BK7238 | ○ |
| [3202088](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202088%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smarte Steckdose mit Verbrauchsmessung | BK7231T | ○ |

**Heizgeräte**

| Artikel | Gerät | Chip |  |
|---|---|---|---|
| [3207853](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/3207853%20-%20Convector%20Heater%202000%20W.yaml) | LSC Smart Connect Konvektorheizung 2000 W | unknown (BK7238 assumed) | ○ |
| [0742978017955](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/0742978017955%20-%20IR%20Panel%20Heater%20500%20W.yaml) | LSC Smart Connect Infrarot-Heizpaneel 500 W | RTL8720CF + Tuya MCU | ○ |

**Sirenen**

| Artikel | Gerät | Chip |  |
|---|---|---|---|
| [970772](Action%20LSC%20Smart%20Connect%20Firmware/devices/siren/970772%20-%20Siren.yaml) | LSC Smart Connect Sirene | RTL8710BN | ✓ |

**Sonstige**

| Artikel | Gerät | Chip |  |
|---|---|---|---|
| [-](Action%20LSC%20Smart%20Connect%20Firmware/devices/incomplete/sensor/PIR%20Sensor.yaml) | LSC Smart Connect Bewegungsmelder | ESP8266 + Tuya MCU | ◐ |
<!-- devices:end -->

Manche Artikelnummern stehen für mehrere Platinen. Die Datei des Geräts listet sie oben auf, deine wählst du mit
`device_variant` ([Einstellungen](#einstellungen)). Wenn du ein Gerät vor dem Flashen öffnest, vergleiche Modul und Pins mit
der Datei.

## Loslegen

> [!WARNING]
> Bei vielen dieser Geräte liegt die ganze Platine auf Netzspannung, auch die Kontakte für den seriellen Adapter. Zieh den
> Stecker, bevor du ein Gerät öffnest, und verbinde es nie mit einem Computer, solange es am Netz hängt. Du flashst auf eigene
> Gefahr, die Garantie ist danach weg. Sichere zuerst die Originalfirmware: Die Sicherung ist dein Weg zurück.

Es sind zwei Schritte: ESPHome einmal auf das Gerät bringen (per Kabel oder mit Glück per WLAN), dann die passende
Firmware nutzen. Was schon mit ESPHome läuft, wird ab dann per WLAN aktualisiert.

| | Für wen |
|---|---|
| [A. Fertige Firmware](#a-fertige-firmware) | Du willst nichts bauen. Eine Datei flashen, das Gerät findet selbst heraus, was es ist. |
| [B. ESPHome in Home Assistant](#b-esphome-in-home-assistant) | Du willst etwas anpassen oder selbst bauen. |
| [C. Remote Package](#c-remote-package) | Wie B, aber ohne Dateien zu kopieren. |

### A. Fertige Firmware

1. Schau in der [Liste](#unterstützte-geräte) nach, welchen Chip dein Gerät hat.
2. Flashe die **Action Smart-Home Custom Firmware** für diesen Chip, `action-lsc-smart-custom-firmware-<chip>` aus dem
   [neuesten Release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases).
   [docs/flashing.md](docs/flashing.md) (englisch) erklärt die Dateien und alle Wege, sie zu flashen.
3. Verbinde dich mit dem Hotspot `action-smart-home-fallback` (Passwort `ESPHome1337`) und wähle dein WLAN. Ein Gerät, das
   vorher in der LSC-App eingerichtet war, verbindet sich von allein damit.
4. Home Assistant findet das Gerät. Stehen die Pins der Originalfirmware noch im Flash, funktioniert die Lampe oder
   Steckdose sofort. Sonst stellt das Gerät ein, zwei Fragen („Taste drücken“, „Welche Farbe zeigt das Licht?“).
5. Drücke **Install Firmware**. Damit bekommt das Gerät die Firmware, die für genau dieses Modell gemacht ist, mit allen
   Effekten und Einstellungen.

Die fertige Firmware jedes Geräts liegt auch in der öffentlichen
[Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection) und lässt sich direkt
flashen.

### B. ESPHome in Home Assistant

Öffne die **Terminal**-App von Home Assistant (Einstellungen → Apps) und füge diese Zeilen nacheinander ein:

```sh
# 1. Put the firmware into your ESPHome folder (run it again to update)
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh

# 2. Find your device: article number, chip, name
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh -s -- list

# 3. Create the device file, here for the plug 3202087.2, named kitchen-plug
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh -s -- new 3202087.2 kitchen-plug
```

Im ESPHome-Dashboard steht jetzt `kitchen-plug`. Klick auf **Install**; fragt das Dashboard nach `wifi_ssid` und
`wifi_password`, trag beides unter **Secrets** ein. Läuft auf dem Gerät noch kein ESPHome, braucht die erste Installation ein
Flash-Werkzeug: Wähle *Manual download* und mach mit [docs/flashing.md](docs/flashing.md) weiter.

<details>
  <summary>Von Hand, ohne das Skript</summary>

[install.sh](install.sh) entpackt `Action-LSC-Smart-Connect-Firmware.zip` aus dem neuesten
[Release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) nach `/config/esphome`. Das geht auch mit
den Apps File editor, Samba oder Studio Code Server:

```
esphome/
├── secrets.yaml
├── kitchen-plug.yaml
└── Action LSC Smart Connect Firmware/
```

Die Gerätedatei zeigt auf diesen Ordner und nennt das Gerät, mit der Artikelnummer oder einem Teil des Namens auf
Deutsch oder Englisch (`Deckenleuchte Skyscape`, `Ceiling Skyscape`). Passt kein Gerät oder mehr als eins, bricht der Build ab
und sagt es:

```yaml
packages:
  lsc: !include Action LSC Smart Connect Firmware/device.yaml

substitutions:
  device_identifier: 3202087.2
  device_hostname: kitchen-plug
  device_friendly_name: Kitchen Plug

  # Takes wifi_ssid and wifi_password from your secrets.yaml. Leave it out if you have a wifi: block of your own
  wifi_secrets: true
```

Jedes Update ersetzt den Ordner, ändere also nichts darin: Alles lässt sich in deiner eigenen Datei überschreiben.
`install.sh --ref main` holt den neuesten Stand statt des Releases, `--dir <Ordner>` nimmt einen anderen ESPHome-Ordner.

</details>

### C. Remote Package

ESPHome kann sich die Dateien selbst holen. Leg im ESPHome-Dashboard ein Gerät an und ersetze sein YAML durch:

```yaml
packages:
  device:
    url: https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware
    ref: main
    files:
      - path: Action LSC Smart Connect Firmware/device.yaml
        vars: { device: 3202087.2, firmware_from: main }

substitutions:
  device_hostname: kitchen-plug
  device_friendly_name: Kitchen Plug

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
```

`main` macht jede Änderung mit. Wer auf einer Version bleiben will, trägt bei `ref` und `firmware_from` das Tag eines Releases
ein. Weitere Vorlagen: [examples/](examples).

## Einstellungen

Sie kommen in deiner Gerätedatei unter `substitutions:`.

| Substitution | Standard | |
|---|---|---|
| `device_hostname` | - | **Pflicht.** Netzwerkname des Geräts |
| `device_friendly_name` | aus dem Hostnamen | Name in Home Assistant |
| `device_variant` | erste Variante | Die Platine, bei Artikelnummern mit mehreren |
| `language` | `en` | Sprache der Namen, bis am Gerät eine gewählt wird (`de` für Deutsch) |
| `wifi_secrets` | `false` | `true` nimmt `wifi_ssid` und `wifi_password` aus der secrets.yaml |
| `wifi_fallback_ap_password` | `ESPHome1337` | Passwort des Notfall-Hotspots. Bitte ändern |
| `wifi_power_save_mode` | `NONE` | `LIGHT`: weniger Wärme, langsamere Reaktion |
| `hdmi_sync_box` | `NONE` | Lampen: `AUTO` folgt einer [HDMI Sync Box](docs/tv_sync.md) im Netz |
| `preferences_save_delay` | `2s` | Wie lange nach einer Änderung der Zustand ins Flash geschrieben wird |
| `debug` | `false` | Ausführliches Log und alle Diagnose-Entitäten |

Jede andere Substitution der Gerätedatei und aus `lib/` lässt sich genauso überschreiben, zum Beispiel
`light_transition_length`. Die Verbindung zu Home Assistant verschlüsselst du mit

```yaml
api:
  encryption:
    key: !secret kitchen_plug_api_key
```

## Sprache

Eine Firmware enthält alle Sprachen: Englisch, Niederländisch, Französisch, Deutsch, Italienisch, Spanisch, Portugiesisch,
Polnisch, Tschechisch, Slowakisch, Rumänisch, Kroatisch, Slowenisch, Bulgarisch und Ungarisch. Wähle deine auf der
Geräteseite unter „Firmware Language“ (Konfiguration). Das Gerät startet einmal neu, danach zeigt Home Assistant die neuen
Namen; Entitäts-IDs bleiben englisch, der Verlauf bleibt erhalten.

Auswahloptionen und Effektnamen bleiben englisch, weil Automationen damit vergleichen.

## Lichtgruppen

Trag bei mehreren Lampen unter „Light Group“ denselben Namen mit einer Nummer ein, `Wohnzimmer 1` und `Wohnzimmer 2`. Gerät 1
hat dann ein zweites Licht „Wohnzimmer“, das alle zusammen über das lokale Netz schaltet: an, aus, Helligkeit, Farbe und
Weißton. Jedes Gerät behält sein eigenes Licht.
[So funktioniert es](Action%20LSC%20Smart%20Connect%20Firmware/components/light_group/light_group.md) (englisch).

## Sync

Lampen können Farben zeigen, die ein anderes Programm ihnen schickt. Wähle die Quelle unter „Sync Protocol“ und sende an die
IP-Adresse der Lampe:

| Quelle | Port | Kommt von |
|---|---|---|
| E1.31 / sACN | UDP 5568 | OpenRGB, xLights, Jinx! (Universe 1, Rot, Grün, Blau je LED) |
| WLED Realtime | UDP 21324 | Hyperion, LedFx, Prismatik, WLED (DRGB, DRGBW, DNRGB, WARLS) |
| HDMI Sync Box | UDP 18511 | Die Box von Eurodomest, für Lampen neben dem Fernseher: [docs/tv_sync.md](docs/tv_sync.md) |

Auf einem Streifen bekommt jede LED ihre Farbe, jede andere Lampe zeigt die erste. „None“ beendet die Übertragung.

## Voraussetzungen

- ESPHome **2026.8.0** oder neuer. Jede Änderung wird gegen diese und die neueste Version geprüft. Die Aurora Desk Lamp
  (3225182) braucht 2026.11.0.
- Home Assistant ist keine Pflicht.

## Hilfe gesucht

Die meisten Dateien mit ○ sind ihrem Gerät noch nie begegnet. Hast du eins davon: Flashe es und schreib ein Issue, was
funktioniert, dann bekommt es sein ✓. Dein Gerät fehlt? Die Dump-Firmware
([docs/flashing.md](docs/flashing.md#what-to-flash)) liest die Pins aus der Originalfirmware, und
[docs/adding_a_device.md](docs/adding_a_device.md) macht daraus eine Gerätedatei.

**Veröffentliche nie einen Flash-Dump.** Er enthält dein WLAN-Passwort und die Schlüssel des Geräts.

## Mehr

Die weitere Dokumentation ist englisch, die Übersicht steht in der [englischen README](README.md#documentation), ebenso der
[Dank](README.md#credits) an alle, die ihre Geräte geöffnet und aufgeschrieben haben, was sie fanden. Was sich geändert hat:
[CHANGELOG.md](CHANGELOG.md).

Dieses Projekt gehört nicht zu Action, LSC, Eurodomest oder Tuya.

## Lizenz

[MIT](LICENSE). Nutzen, ändern, Geräte damit verkaufen: alles erlaubt, solange der Copyright-Hinweis erhalten bleibt.
