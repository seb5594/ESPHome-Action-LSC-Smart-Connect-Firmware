#!/usr/bin/env python3
"""The pages of the public Collection repository: README (English, German) and one page per chip.

    collection_readme.py --manifest manifest.json --out folder [--public https://host/owner/repo]

The firmware itself stays what it was: one release per device (tag <build>-<product name>), every file an attachment of
that release, because Gitea and GitHub count the downloads of release attachments and of nothing else (scripts/download_stats.py
adds them up). The repository tree only holds what leads to them, in the order of the chips and, inside a chip, of the article numbers:

    README.md, README.de.md      the instructions (docs/collection/head.*.md, {manifest_url} is the manifest.json of the repository)
                                 and the table of all devices by article number
    manifest.json                what the devices read (written by publish_collection.py)
    bk7231n/README.md ...        per chip: the tools that fit it, every device with its files by format (a spoiler each)

Chip first because the chip decides which files fit and which flashing tool reaches the device at all, and because the chips
come in a rough order of time (BK7231T, BK7231N, BK7238). Article number second: Action numbers its products as they come.
The dates are those of docs/devices.json (catalog dates, otherwise estimates marked `~`).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
STATS = "https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases/tag/download-stats"

CHIPS = {  # in the order of their time on the market
    "bk7231t": "BK7231T", "bk7231n": "BK7231N", "bk7238": "BK7238", "rtl8710bn": "RTL8710BN", "rtl8720cf": "RTL8720CF", "ln882h": "LN882H",
}
BEKEN = {"bk7231t", "bk7231n", "bk7238"}
# format: (file suffix, English, German, tool English, tool German)
FORMATS = [
    ("esphome-ota.uf2", "ESPHome update (UF2)", "ESPHome-Update (UF2)", "ltchiptool over UART, or the web page of a device that runs ESPHome",
     "ltchiptool per UART oder die Webseite eines Geräts mit ESPHome"),
    ("app-partition-0x11000.bin", "App partition at 0x11000", "App-Partition bei 0x11000", "bk7231tools or ltchiptool over UART", "bk7231tools oder ltchiptool per UART"),
    ("openbeken-ota.rbl", "OpenBeken OTA", "OpenBeken-OTA", "OTA page of OpenBeken", "OTA-Seite von OpenBeken"),
    ("tuya-cloudcutter-ota.ug.bin", "Cloudcutter OTA", "Cloudcutter-OTA", "tuya-cloudcutter, device with the original Tuya firmware",
     "tuya-cloudcutter, Gerät mit der originalen Tuya-Firmware"),
    ("app-partition-0xb000.bin", "OTA 1 image at 0xB000", "OTA-1-Image bei 0xB000", "ltchiptool over UART", "ltchiptool per UART"),
]
OF_CHIP = {"bk7231t": FORMATS[:4], "bk7231n": FORMATS[:4], "bk7238": FORMATS[:4], "rtl8710bn": [FORMATS[0], FORMATS[4]]}

TEXT = {
    "en": {
        "devices": "## Devices", "find": "Find your device by the chip on its board: the module name tells it (CB... = BK7231N, WB... = BK7231T, T1... = BK7238).",
        "table": ["Article", "Device", "Chip", "Released", "Sold until", "Release (files)"],
        "dates": "**Released** and **Sold until**: dates where known, otherwise estimates marked `~` (the nearest article numbers; see the main repository).",
        "chip_title": "Devices with the {chip}", "back": "[Back to the overview](../README.md)", "other": "Deutsch: [README.de.md](README.de.md)",
        "files": "Files", "format": "Format", "file": "File", "tool": "Tool", "none": "no device yet",
        "tools": {"bk7231t": "UART with ltchiptool or bk7231tools always works. tuya-cloudcutter has profiles for many of these devices (not all).",
                  "bk7231n": "UART with ltchiptool or bk7231tools always works. tuya-cloudcutter has profiles for many of these devices (not all).",
                  "bk7238": "UART with ltchiptool or bk7231tools always works. Over the air only from a device that already runs ESPHome or OpenBeken; profiles of tuya-cloudcutter are rare for the newest devices.",
                  "rtl8710bn": "UART with ltchiptool (the file for 0xB000).", "rtl8720cf": "UART with ltchiptool; the strapping pad PA00 on the bottom of the module has to be reached.",
                  "ln882h": "UART with ltchiptool."},
        "latest": "version",
    },
    "de": {
        "devices": "## Geräte", "find": "Das Gerät findest du über den Chip auf der Platine: der Modulname verrät ihn (CB... = BK7231N, WB... = BK7231T, T1... = BK7238).",
        "table": ["Artikel", "Gerät", "Chip", "Erschienen", "Verkauft bis", "Release (Dateien)"],
        "dates": "**Erschienen** und **Verkauft bis**: Daten, wo bekannt, sonst Schätzungen mit `~` (nach den nächsten Artikelnummern; siehe Hauptrepository).",
        "chip_title": "Geräte mit dem {chip}", "back": "[Zurück zur Übersicht](../README.de.md)", "other": "English: [README.md](README.md)",
        "files": "Dateien", "format": "Format", "file": "Datei", "tool": "Werkzeug", "none": "noch kein Gerät",
        "tools": {"bk7231t": "UART mit ltchiptool oder bk7231tools geht immer. tuya-cloudcutter hat Profile für viele dieser Geräte (nicht alle).",
                  "bk7231n": "UART mit ltchiptool oder bk7231tools geht immer. tuya-cloudcutter hat Profile für viele dieser Geräte (nicht alle).",
                  "bk7238": "UART mit ltchiptool oder bk7231tools geht immer. Über die Luft nur von einem Gerät, das schon ESPHome oder OpenBeken ausführt; Cloudcutter-Profile sind bei den neuesten Geräten selten.",
                  "rtl8710bn": "UART mit ltchiptool (die Datei für 0xB000).", "rtl8720cf": "UART mit ltchiptool; der Strapping-Pad PA00 auf der Unterseite des Moduls muss erreichbar sein.",
                  "ln882h": "UART mit ltchiptool."},
        "latest": "Version",
    },
}


# Warnings about reported hardware variants of a published build. These are
# documentation only: the manifest, build IDs and download links are unchanged.
VARIANT_WARNINGS = {
    ("970762", "bk7231t"): {
        "en": "**970762 v2.0 — module variants:** The same marking has been reported with WB2S (BK7231T) and TYWE2S (ESP8285). This build is for WB2S/BK7231T only; it does not support TYWE2S/ESP8285. The article number and v2.0 marking alone do not identify the module. Sources: [Collection issue #2](https://github.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/issues/2) and [owner reports #3 and #5](https://www.elektroda.com/rtvforum/topic3944507.html).",
        "de": "**970762 v2.0 — Modulvarianten:** Dieselbe Kennzeichnung wurde sowohl mit WB2S (BK7231T) als auch mit TYWE2S (ESP8285) gemeldet. Dieser Build ist ausschließlich für WB2S/BK7231T bestimmt; TYWE2S/ESP8285 wird nicht unterstützt. Artikelnummer und v2.0-Kennzeichnung allein identifizieren das Modul nicht eindeutig. Quellen: [Collection-Issue #2](https://github.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/issues/2) und [Erfahrungsberichte #3 und #5](https://www.elektroda.com/rtvforum/topic3944507.html).",
    },
}


def variant_warning(lang, row):
    return VARIANT_WARNINGS.get((row["build"], row["chip"]), {}).get(lang)


def article_order(build):
    match = re.match(r"(\d+)(?:\.(\d+))?(?:-(\d+))?", str(build))
    return (int(match.group(1)), int(match.group(2) or 0), match.group(3) or "", str(build)) if match else (10**15, 0, "", str(build))


def device_rows(manifest, devices):
    """One row per published build, with the article record of docs/devices.json when there is one."""
    by_build = {}
    for device in devices.get("devices", []):
        for build in device.get("builds", []):
            by_build[build["build"]] = device
    rows = []
    for build, entry in manifest.get("devices", {}).items():
        device = by_build.get(build) or by_build.get(build.split("-")[0], {})
        rows.append({"build": build, "entry": entry, "released": device.get("released", "-") or "-", "sold_until": device.get("sold_until", "") or "",
                     "chip": entry.get("chip", "")})
    return sorted(rows, key=lambda row: article_order(row["build"]))


def on_github(public):
    return urlsplit(public).hostname == "github.com"


def manifest_url(public):
    """The manifest.json as a page to read, not the raw file the devices fetch."""
    return f"{public}/blob/main/manifest.json" if on_github(public) else f"{public}/src/branch/main/manifest.json"


def counts_line(lang, public):
    """Where the downloads are counted. Only the Gitea Collection has its totals in the Downloads release of the main repository."""
    if on_github(public):
        return ("Every file is an attachment of its release, so every download is counted by GitHub." if lang == "en"
                else "Jede Datei hängt an ihrem Release, deshalb zählt GitHub jeden Download.")
    return (f"Every file is an attachment of its release, so every download is counted by Gitea; the totals are in the [Downloads release]({STATS})."
            if lang == "en" else
            f"Jede Datei hängt an ihrem Release, deshalb zählt Gitea jeden Download; die Summen stehen im [Downloads-Release]({STATS}).")


def release_link(public, entry):
    return f"[`{entry['tag']}`]({public}/releases/tag/{quote(entry['tag'])})"


def overview(lang, rows, head, public):
    t = TEXT[lang]
    out = [head.rstrip("\n").replace("{manifest_url}", manifest_url(public)), "", t["devices"], "", t["find"], ""]
    for row in rows:
        warning = variant_warning(lang, row)
        if warning:
            out.extend([warning, ""])
    chips = [c for c in CHIPS if any(r["chip"] == c for r in rows)]
    out.append(" · ".join(f"[{CHIPS[c]}]({c}/README{'.de' if lang == 'de' else ''}.md) ({sum(1 for r in rows if r['chip'] == c)})" for c in chips))
    out += ["", t["dates"], "", counts_line(lang, public), "", "| " + " | ".join(t["table"]) + " |", "|" + "---|" * len(t["table"])]
    for row in rows:
        out.append(f"| {row['build']} | {row['entry']['name']} | {CHIPS.get(row['chip'], row['chip'])} | {row['released']} | {row['sold_until']} | {release_link(public, row['entry'])} |")
    out += ["", "*The firmware is published here by an automatic build whenever a device changes or is added.*" if lang == "en"
            else "*Die Firmware wird hier von einem automatischen Build veröffentlicht, sobald sich ein Gerät ändert oder neu ist.*"]
    return "\n".join(out) + "\n"


def file_names(entry, chip):
    stem = entry["file"][: -len(".esphome-ota.uf2")] if entry["file"].endswith(".esphome-ota.uf2") else entry["file"].rsplit(".", 1)[0]
    return [(fmt, f"{stem}.{fmt[0]}") for fmt in OF_CHIP.get(chip, FORMATS[:1])]


def chip_page(lang, chip, rows, public):
    t = TEXT[lang]
    mine = [r for r in rows if r["chip"] == chip]
    out = [f"# {t['chip_title'].format(chip=CHIPS[chip])}", "", f"{t['back']} · {t['other']}", "", t["tools"].get(chip, ""), "",
           "| " + " | ".join([t["table"][0], t["table"][1], t["table"][3], t["table"][4], t["latest"].capitalize() if lang == "en" else t["latest"]]) + " |", "|---|---|---|---|---|"]
    for row in mine:
        out.append(f"| {row['build']} | {row['entry']['name']} | {row['released']} | {row['sold_until']} | {row['entry']['version']} |")
    out.append("")
    for row in mine:
        entry = row["entry"]
        out += ["<details>", f"<summary><b>{row['build']}</b> - {entry['name']} ({t['latest']} {entry['version']})</summary>", ""]
        warning = variant_warning(lang, row)
        if warning:
            out.extend([warning, ""])
        out += [f"| {t['format']} | {t['file']} | {t['tool']} |", "|---|---|---|"]
        for fmt, name in file_names(entry, chip):
            tool = fmt[3] if lang == "en" else fmt[4]
            out.append(f"| {fmt[1] if lang == 'en' else fmt[2]} | [`{name}`]({public}/releases/download/{quote(entry['tag'])}/{quote(name)}) | {tool} |")
        out += ["", f"{release_link(public, entry)}", "", "</details>", ""]
    return "\n".join(out).rstrip("\n") + "\n"


def build(manifest, devices, heads, public):
    """{path: text} of every page."""
    rows = device_rows(manifest, devices)
    pages = {}
    for lang in ("en", "de"):
        pages["README.md" if lang == "en" else "README.de.md"] = overview(lang, rows, heads[lang], public)
        for chip in CHIPS:
            if any(r["chip"] == chip for r in rows):
                pages[f"{chip}/README{'.de' if lang == 'de' else ''}.md"] = chip_page(lang, chip, rows, public)
    return pages


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--public", default="https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection")
    args = parser.parse_args(argv)
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    devices = json.loads((ROOT / "docs" / "devices.json").read_text(encoding="utf-8"))
    heads = {lang: (ROOT / "docs" / "collection" / f"head.{lang}.md").read_text(encoding="utf-8") for lang in ("en", "de")}
    pages = build(manifest, devices, heads, args.public)
    for path, text in pages.items():
        target = Path(args.out) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(pages)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
