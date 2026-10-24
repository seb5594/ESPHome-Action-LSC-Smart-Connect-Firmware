// The project page: device list, language, and the web flasher around
// beken.js. Plain modules, no build step.

import { BekenFlasher } from "./beken.js";

const SERIAL_CHIPS = ["bk7231n", "bk7231t", "bk7238"];
const APP_ADDRESS = 0x11000;

// --- texts ----------------------------------------------------------------------

const TEXTS = {
  en: {
    hero_title: "Your Action smart home devices, without the cloud",
    hero_lead: "Free firmware for the lights, plugs and sirens of LSC Smart Connect, LSC Battletron and Eurodomest: ESPHome, local, in Home Assistant, in English and German.",
    hero_flash: "Flash in the browser",
    hero_devices: "Supported devices",
    how_title: "How it works",
    how_1_title: "Flash the starter",
    how_1_text: "Over serial right here, or over the air with tuya-cloudcutter. One starter per chip, the page finds the chip itself.",
    how_2_title: "Join its WiFi",
    how_2_text: "The device opens the hotspot \"lsc-starter-…-fallback\" (password ESPHome1337). Enter your network there.",
    how_3_title: "It recognises itself",
    how_3_text: "From what the original firmware left behind, or with a question or two. Then it installs the firmware of your device from the latest release.",
    flash_title: "Flash in the browser",
    no_serial: "This browser can't talk to serial ports. Use Chrome or Edge on a computer.",
    choose_device: "Device",
    target_starter: "Recognise it automatically",
    target_starter_text: "Flashes the starter of the chip, it finds out the rest.",
    target_device: "I know my device",
    target_device_text: "The article number is on the label and on the receipt.",
    device_search: "Article number or name",
    firmware_language: "Language of the firmware",
    options: "Options",
    option_backup: "Save the original firmware first (2 MB, keeps the way back)",
    option_fast: "Fast transfer (921600 baud). Off for long or cheap cables.",
    option_file: "Or a firmware file of your own (image_*.0x011000.crc / .bin):",
    flash_button: "Connect and flash",
    progress_title: "Progress",
    progress_idle: "Waiting for you.",
    backup_download: "Download the backup",
    log: "Log",
    wiring_title: "Wiring and download mode",
    wiring_text: "A USB serial adapter at 3.3 V (not 5 V): adapter TX to RX1 of the module, RX to TX1, GND to GND, 3.3 V to VCC. Never on mains while the device is open.",
    wiring_boot: "The bootloader only listens for a moment after the start: click \"Connect and flash\", then power the module up (or connect CEN to GND for a moment) when the page asks for it. Adapters with RTS wired to CEN do this by themselves.",
    devices_title: "Supported devices",
    filter_placeholder: "Article number, name, chip",
    undocumented_title: "Known devices without firmware yet",
    footer: "MIT license. Not affiliated with Action, Tuya or LSC. Flashing is at your own risk: open devices only without mains.",
    kind_all: "All",
    kind_light: "Lights",
    kind_socket: "Plugs",
    kind_siren: "Sirens",
    kind_other: "Other",
    status_tested: "tested",
    status_untested: "not tested yet",
    status_unfinished: "unfinished",
    flash_this: "Flash this",
    device_file: "Device file",
    no_firmware: "no ready-made firmware",
    step_connect: "Connect to the chip",
    step_backup: "Save the original firmware",
    step_download: "Get the firmware",
    step_write: "Write",
    step_restart: "Restart",
    waiting_power: "Now power the device up (or tap CEN to GND)…",
    pick_device: "Pick a device first.",
    chosen_device: "Chosen: {name} ({chip})",
    unknown_device: "No device with that number or name.",
    wrong_chip: "This firmware is for the {wanted}, the device has a {found}.",
    unsupported_chip: "The {chip} can't be flashed here, see \"Wiring and download mode\".",
    missing_firmware: "The firmware file is not on this page yet ({file}). It comes with the next release.",
    done: "Done. The device restarts: join its hotspot and enter your network.",
    failed: "Failed: {error}",
    backup_saved: "Backup read ({size} kB). Keep it safe: it is the original firmware of this device.",
  },
  de: {
    hero_title: "Deine Action-Smart-Home-Geräte, ohne Cloud",
    hero_lead: "Freie Firmware für die Leuchten, Steckdosen und Sirenen von LSC Smart Connect, LSC Battletron und Eurodomest: ESPHome, lokal, in Home Assistant, auf Deutsch und Englisch.",
    hero_flash: "Im Browser flashen",
    hero_devices: "Unterstützte Geräte",
    how_title: "So geht's",
    how_1_title: "Starter flashen",
    how_1_text: "Seriell direkt hier oder per Funk mit tuya-cloudcutter. Ein Starter pro Chip, die Seite erkennt den Chip selbst.",
    how_2_title: "Mit seinem WLAN verbinden",
    how_2_text: "Das Gerät öffnet den Hotspot \"lsc-starter-…-fallback\" (Passwort ESPHome1337). Dort trägst du dein Netz ein.",
    how_3_title: "Es erkennt sich selbst",
    how_3_text: "An dem, was die Originalfirmware hinterlassen hat, oder mit ein, zwei Fragen. Dann installiert es die Firmware deines Geräts aus dem neuesten Release.",
    flash_title: "Im Browser flashen",
    no_serial: "Dieser Browser kann nicht mit seriellen Schnittstellen reden. Nimm Chrome oder Edge auf einem Computer.",
    choose_device: "Gerät",
    target_starter: "Automatisch erkennen",
    target_starter_text: "Flasht den Starter des Chips, der findet den Rest heraus.",
    target_device: "Ich kenne mein Gerät",
    target_device_text: "Die Artikelnummer steht auf dem Etikett und auf dem Kassenbon.",
    device_search: "Artikelnummer oder Name",
    firmware_language: "Sprache der Firmware",
    options: "Optionen",
    option_backup: "Erst die Originalfirmware sichern (2 MB, hält den Rückweg offen)",
    option_fast: "Schnelle Übertragung (921600 Baud). Aus bei langen oder billigen Kabeln.",
    option_file: "Oder eine eigene Firmware-Datei (image_*.0x011000.crc / .bin):",
    flash_button: "Verbinden und flashen",
    progress_title: "Fortschritt",
    progress_idle: "Wartet auf dich.",
    backup_download: "Sicherung herunterladen",
    log: "Protokoll",
    wiring_title: "Verkabelung und Download-Modus",
    wiring_text: "Ein USB-Seriell-Adapter mit 3,3 V (nicht 5 V): TX des Adapters an RX1 des Moduls, RX an TX1, GND an GND, 3,3 V an VCC. Nie am Netz, solange das Gerät offen ist.",
    wiring_boot: "Der Bootloader hört nur kurz nach dem Start zu: \"Verbinden und flashen\" klicken, dann das Modul einschalten (oder CEN kurz an GND), wenn die Seite darum bittet. Adapter mit RTS an CEN machen das selbst.",
    devices_title: "Unterstützte Geräte",
    filter_placeholder: "Artikelnummer, Name, Chip",
    undocumented_title: "Bekannte Geräte ohne Firmware bisher",
    footer: "MIT-Lizenz. Keine Verbindung zu Action, Tuya oder LSC. Flashen auf eigene Gefahr: Geräte nur ohne Netzspannung öffnen.",
    kind_all: "Alle",
    kind_light: "Leuchten",
    kind_socket: "Steckdosen",
    kind_siren: "Sirenen",
    kind_other: "Sonstige",
    status_tested: "getestet",
    status_untested: "noch nicht getestet",
    status_unfinished: "unfertig",
    flash_this: "Dieses flashen",
    device_file: "Gerätedatei",
    no_firmware: "keine fertige Firmware",
    step_connect: "Mit dem Chip verbinden",
    step_backup: "Originalfirmware sichern",
    step_download: "Firmware holen",
    step_write: "Schreiben",
    step_restart: "Neu starten",
    waiting_power: "Jetzt das Gerät einschalten (oder CEN kurz an GND)…",
    pick_device: "Wähle zuerst ein Gerät.",
    chosen_device: "Gewählt: {name} ({chip})",
    unknown_device: "Kein Gerät mit dieser Nummer oder diesem Namen.",
    wrong_chip: "Diese Firmware ist für den {wanted}, im Gerät steckt ein {found}.",
    unsupported_chip: "Den {chip} kann diese Seite nicht flashen, siehe \"Verkabelung und Download-Modus\".",
    missing_firmware: "Die Firmware-Datei liegt noch nicht auf dieser Seite ({file}). Sie kommt mit dem nächsten Release.",
    done: "Fertig. Das Gerät startet neu: verbinde dich mit seinem Hotspot und trag dein Netz ein.",
    failed: "Fehlgeschlagen: {error}",
    backup_saved: "Sicherung gelesen ({size} kB). Heb sie gut auf: Das ist die Originalfirmware dieses Geräts.",
  },
};

// The features of devices.json in German, where they differ.
const FEATURES_DE = [
  [/^(\d+) sockets$/, "$1 Steckdosen"],
  [/^1 socket$/, "1 Steckdose"],
  [/^(\d+) buttons$/, "$1 Tasten"],
  [/^(\d+) variants$/, "$1 Varianten"],
  [/^button$/, "Taste"],
  [/^energy monitoring$/, "Verbrauchsmessung"],
  [/^microphone$/, "Mikrofon"],
  [/^addressable$/, "einzeln adressierbar"],
  [/^alarm sounds, light, melodies$/, "Alarmtöne, Licht, Melodien"],
  [/^LED driver missing$/, "LED-Treiber fehlt"],
];

const state = {
  language: "en",
  firmwareLanguage: "en",
  kind: "all",
  data: { devices: [], undocumented: [], starters: [] },
  build: null,
};

const $ = (selector) => document.querySelector(selector);
const text = (key, values = {}) =>
  (TEXTS[state.language][key] ?? TEXTS.en[key] ?? key).replace(/\{(\w+)\}/g, (_, name) => values[name] ?? "");

function storage(key, value) {
  try {
    if (value === undefined) return localStorage.getItem(key);
    localStorage.setItem(key, value);
  } catch {
    return null;
  }
  return value;
}

function snackbar(message) {
  const bar = $("#snackbar");
  bar.textContent = message;
  bar.classList.add("visible");
  clearTimeout(snackbar.timer);
  snackbar.timer = setTimeout(() => bar.classList.remove("visible"), 5000);
}

// --- language -----------------------------------------------------------------------

function setLanguage(language) {
  state.language = language;
  storage("language", language);
  document.documentElement.lang = language;
  for (const element of document.querySelectorAll("[data-text]")) element.textContent = text(element.dataset.text);
  for (const element of document.querySelectorAll("[data-placeholder]")) element.placeholder = text(element.dataset.placeholder);
  for (const button of document.querySelectorAll("[data-page-language]"))
    button.setAttribute("aria-pressed", button.dataset.pageLanguage === language);
  setFirmwareLanguage(language);
  renderDevices();
  renderDeviceOptions();
}

function setFirmwareLanguage(language) {
  state.firmwareLanguage = language;
  for (const button of document.querySelectorAll("[data-firmware-language]"))
    button.setAttribute("aria-pressed", button.dataset.firmwareLanguage === language);
}

const deviceName = (device) => device.names?.[state.language] ?? device.name;

function feature(name) {
  if (state.language !== "de") return name;
  for (const [pattern, replacement] of FEATURES_DE) if (pattern.test(name)) return name.replace(pattern, replacement);
  return name;
}

// --- the device list ------------------------------------------------------------------

function renderKinds() {
  const kinds = ["all", ...new Set(state.data.devices.map((device) => device.kind))];
  const group = $("#filter-kinds");
  group.replaceChildren(
    ...kinds.map((kind) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "chip";
      chip.dataset.kind = kind;
      chip.setAttribute("aria-pressed", kind === state.kind);
      chip.addEventListener("click", () => {
        state.kind = kind;
        renderKinds();
        renderDevices();
      });
      chip.textContent = text(`kind_${kind}`);
      return chip;
    }),
  );
}

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function renderDevices() {
  renderKinds();
  const filter = $("#filter-text").value.trim().toLowerCase();
  const devices = state.data.devices.filter((device) => {
    if (state.kind !== "all" && device.kind !== state.kind) return false;
    const haystack = [device.article, device.name, ...Object.values(device.names), device.chip, ...device.aliases]
      .join(" ")
      .toLowerCase();
    return !filter || haystack.includes(filter);
  });

  $("#device-grid").replaceChildren(
    ...devices.map((device) => {
      const card = element("article", "card device-card");
      const header = element("header");
      header.append(element("span", "article", device.article), element("span", `badge ${device.status}`, text(`status_${device.status}`)));
      card.append(header, element("h3", "", deviceName(device)));
      const facts = [device.chip, device.module, device.since !== "-" ? device.since : ""].filter(Boolean).join(" · ");
      card.append(element("p", "facts", facts));
      card.append(element("p", "facts", device.features.map(feature).join(", ")));
      if (device.note) card.append(element("p", "facts", device.note));
      if (device.aliases.length) card.append(element("p", "facts", device.aliases.join(", ")));

      const actions = element("div", "actions");
      if (device.builds.length) {
        const flash = element("button", "button tonal");
        flash.type = "button";
        flash.append(element("span", "material-symbols-rounded", "bolt"), element("span", "", text("flash_this")));
        flash.addEventListener("click", () => chooseBuild(device.builds[0].build, true));
        actions.append(flash);
      } else {
        actions.append(element("span", "facts", text("no_firmware")));
      }
      const link = element("a", "button outlined", text("device_file"));
      link.href = device.file;
      actions.append(link);
      card.append(actions);
      return card;
    }),
  );

  $("#undocumented-list").replaceChildren(
    ...state.data.undocumented.map((entry) => {
      const item = element("li");
      const label = `${entry.id !== "-" ? entry.id + " · " : ""}${entry.name} (${entry.chip})`;
      if (entry.source) {
        const link = element("a", "", label);
        link.href = entry.source;
        item.append(link);
      } else {
        item.textContent = label;
      }
      return item;
    }),
  );
}

// --- choosing what to flash ----------------------------------------------------------------

function allBuilds() {
  return state.data.devices.flatMap((device) =>
    device.builds.map((build) => ({ ...build, device, label: `${build.build} · ${deviceName(device)}` })),
  );
}

function renderDeviceOptions() {
  $("#device-options").replaceChildren(
    ...allBuilds().map((build) => {
      const option = document.createElement("option");
      option.value = build.label;
      return option;
    }),
  );
  if (state.build) $("#device-chosen").textContent = text("chosen_device", { name: state.build.label, chip: state.build.chip.toUpperCase() });
}

function chooseBuild(query, scroll = false) {
  const value = query.trim().toLowerCase();
  const builds = allBuilds();
  const matches = value.length >= 3 ? builds.filter((build) => build.label.toLowerCase().includes(value)) : [];
  const found =
    builds.find((build) => build.label.toLowerCase() === value || build.build === value) ??
    (matches.length === 1 ? matches[0] : null);
  state.build = found ?? null;
  $("#device-chosen").textContent = found
    ? text("chosen_device", { name: found.label, chip: found.chip.toUpperCase() })
    : value
      ? text("unknown_device")
      : "";
  if (found && scroll) {
    document.querySelector('input[name="target"][value="device"]').checked = true;
    $("#device-field").hidden = false;
    $("#device-search").value = found.label;
    location.hash = "flash";
  }
}

// --- the flasher -------------------------------------------------------------------------------

const STEPS = ["connect", "backup", "download", "write", "restart"];

function showSteps(withBackup) {
  $("#progress-steps").replaceChildren(
    ...STEPS.filter((step) => step !== "backup" || withBackup).map((step) => {
      const item = element("li");
      item.dataset.step = step;
      item.append(element("span", "material-symbols-rounded", "radio_button_unchecked"), element("span", "", text(`step_${step}`)));
      return item;
    }),
  );
}

function markStep(step, how) {
  for (const item of document.querySelectorAll("#progress-steps li")) {
    if (item.dataset.step !== step) continue;
    item.className = how;
    item.querySelector(".material-symbols-rounded").textContent =
      { active: "pending", done: "check_circle", failed: "error" }[how];
  }
}

function progress(fraction, message) {
  $("#progress-value").style.width = `${Math.round(fraction * 100)}%`;
  if (message !== undefined) $("#progress-text").textContent = message;
}

function log(line) {
  const output = $("#log");
  output.textContent += `${new Date().toLocaleTimeString()}  ${line}\n`;
  output.scrollTop = output.scrollHeight;
}

// Web Serial as the transport beken.js expects.
class WebSerialTransport {
  constructor(port) {
    this.port = port;
  }

  async open(baudRate) {
    await this.port.open({ baudRate, bufferSize: 16384 });
    this.reader = this.port.readable.getReader();
    this.pending = null;
  }

  async close() {
    if (this.reader) {
      await this.reader.cancel().catch(() => {});
      this.reader.releaseLock();
      this.reader = null;
    }
    await this.port.close().catch(() => {});
  }

  async write(bytes) {
    const writer = this.port.writable.getWriter();
    try {
      await writer.write(bytes);
    } finally {
      writer.releaseLock();
    }
  }

  // A read that is still running stays pending for the next call, so no
  // bytes get lost between two timeouts.
  async read(timeoutMs) {
    this.pending ??= this.reader.read();
    let timer;
    const timeout = new Promise((resolve) => (timer = setTimeout(() => resolve(null), Math.max(1, timeoutMs))));
    const result = await Promise.race([this.pending, timeout]);
    clearTimeout(timer);
    if (result === null) return null;
    this.pending = null;
    return result.done ? null : result.value;
  }

  async setBaudRate(rate) {
    await this.close();
    await this.open(rate);
  }

  async setSignals(signals) {
    await this.port.setSignals(signals).catch(() => {});
  }
}

async function firmwareFor(chip) {
  const own = $("#own-file").files[0];
  if (own) return { name: own.name, data: new Uint8Array(await own.arrayBuffer()) };

  const starter = document.querySelector('input[name="target"]:checked').value === "starter";
  const build = starter ? `starter-${chip}` : state.build.build;
  const file = `lsc-${build}-${state.firmwareLanguage}.0x011000.bin`;
  const response = await fetch(`firmware/${file}`);
  if (!response.ok) throw new Error(text("missing_firmware", { file }));
  return { name: file, data: new Uint8Array(await response.arrayBuffer()) };
}

async function flash(event) {
  event.preventDefault();
  const starter = document.querySelector('input[name="target"]:checked').value === "starter";
  if (!starter && !state.build && !$("#own-file").files[0]) {
    snackbar(text("pick_device"));
    return;
  }

  const withBackup = $("#backup").checked;
  const button = $("#flash-button");
  button.disabled = true;
  $("#log").textContent = "";
  $("#backup-link").hidden = true;
  showSteps(withBackup);
  progress(0, "");

  let port, transport, current;
  try {
    port = await navigator.serial.requestPort();
    transport = new WebSerialTransport(port);
    await transport.open(115200);
    const flasher = new BekenFlasher(transport, log);

    current = "connect";
    markStep(current, "active");
    progress(0, text("waiting_power"));
    const chip = await flasher.connect({ baudRate: $("#fast").checked ? 921600 : 115200 });
    if (!SERIAL_CHIPS.includes(chip)) throw new Error(text("unsupported_chip", { chip: chip.toUpperCase() }));
    if (!starter && state.build && !$("#own-file").files[0] && state.build.chip !== chip)
      throw new Error(text("wrong_chip", { wanted: state.build.chip.toUpperCase(), found: chip.toUpperCase() }));
    markStep(current, "done");
    progress(0, `${chip.toUpperCase()}, ${flasher.flashSize / 0x100000} MB`);

    if (withBackup) {
      current = "backup";
      markStep(current, "active");
      const backup = await flasher.readFlash(0, flasher.flashSize, (p) => progress(p));
      const link = $("#backup-link");
      link.href = URL.createObjectURL(new Blob([backup], { type: "application/octet-stream" }));
      link.download = `backup-${chip}-${new Date().toISOString().slice(0, 10)}.bin`;
      link.hidden = false;
      markStep(current, "done");
      progress(1, text("backup_saved", { size: backup.length / 1024 }));
    }

    current = "download";
    markStep(current, "active");
    const firmware = await firmwareFor(chip);
    log(`${firmware.name}: ${firmware.data.length} bytes`);
    markStep(current, "done");

    current = "write";
    markStep(current, "active");
    await flasher.writeFlash(APP_ADDRESS, firmware.data, (p) => progress(p, `${firmware.name}: ${Math.round(p * 100)} %`));
    markStep(current, "done");

    current = "restart";
    markStep(current, "active");
    await flasher.reboot();
    markStep(current, "done");
    progress(1, text("done"));
    snackbar(text("done"));
  } catch (error) {
    if (current) markStep(current, "failed");
    const message = text("failed", { error: error.message });
    progress(0, message);
    log(message);
    snackbar(message);
  } finally {
    await transport?.close();
    button.disabled = false;
  }
}

// --- start --------------------------------------------------------------------------------------

async function start() {
  const saved = storage("language");
  setLanguage(saved ?? (navigator.language.toLowerCase().startsWith("de") ? "de" : "en"));

  for (const button of document.querySelectorAll("[data-page-language]"))
    button.addEventListener("click", () => setLanguage(button.dataset.pageLanguage));
  for (const button of document.querySelectorAll("[data-firmware-language]"))
    button.addEventListener("click", () => setFirmwareLanguage(button.dataset.firmwareLanguage));
  for (const radio of document.querySelectorAll('input[name="target"]'))
    radio.addEventListener("change", () => ($("#device-field").hidden = radio.value !== "device" || !radio.checked));
  $("#device-search").addEventListener("change", (event) => chooseBuild(event.target.value));
  $("#filter-text").addEventListener("input", renderDevices);
  $("#flash-form").addEventListener("submit", flash);

  if (!("serial" in navigator)) {
    $("#no-serial").hidden = false;
    $("#flash-button").disabled = true;
  }

  try {
    state.data = await (await fetch("devices.json")).json();
  } catch (error) {
    log(`devices.json: ${error.message}`);
  }
  renderDevices();
  renderDeviceOptions();
}

start();
