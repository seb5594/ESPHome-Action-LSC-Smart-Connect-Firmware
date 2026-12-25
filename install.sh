#!/bin/sh
# Installs the firmware folder into your ESPHome configuration and creates
# device files, for the Terminal app of Home Assistant or any Linux shell.
#
#   curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh
#       install or update "Action LSC Smart Connect Firmware" (latest release)
#
#   ... | sh -s -- list
#       list the devices: chip, article number and name
#
#   ... | sh -s -- new 3202087.2 kitchen-plug
#   ... | sh -s -- new skyscape living-room-light
#       create kitchen-plug.yaml for the device with that article number, or
#       for the one device whose name contains the word
#
# Options (before the command):
#   --ref main         install a branch or tag instead of the latest release
#   --dir /some/path   the ESPHome folder, found by itself otherwise
#   --url <archive>    install from another archive, e.g. a downloaded release:
#                      --url file:///share/Action-LSC-Smart-Connect-Firmware.zip
#
# Your own files are never touched, only the firmware folder is replaced.

set -eu

REPOSITORY="seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware"
FOLDER="Action LSC Smart Connect Firmware"
ASSET="Action-LSC-Smart-Connect-Firmware.zip"
SELF="curl -fsSL https://gitea.seb5594.xyz/$REPOSITORY/raw/branch/main/install.sh | sh -s --"

ref=""
dir=""
url=""

say() { printf '%s\n' "$*"; }
fail() { printf 'error: %s\n' "$*" >&2; exit 1; }

# The ESPHome folder: /config/esphome in the Terminal app of Home Assistant,
# /homeassistant/esphome in some SSH apps, or the folder you are in when it
# holds a secrets.yaml.
find_esphome_dir() {
  for candidate in "$dir" /config/esphome /homeassistant/esphome "$PWD"; do
    [ -n "$candidate" ] || continue
    if [ -d "$candidate/$FOLDER" ] || [ -f "$candidate/secrets.yaml" ] || [ "$candidate" = "$dir" ]; then
      [ -d "$candidate" ] || fail "$candidate does not exist"
      printf '%s\n' "$candidate"
      return
    fi
  done
  fail "no ESPHome folder found, run this inside it or pass --dir"
}

download() {
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL -o "$2" "$1"
  elif command -v wget >/dev/null 2>&1; then
    wget -q -O "$2" "$1"
  else
    fail "needs curl or wget"
  fi
}

# Without a ref: the archive of the latest release. With a ref: the archive of
# that branch or tag. Either way the firmware takes its components from the
# installed folder, a build downloads nothing from this project.
install() {
  esphome_dir=$(find_esphome_dir)
  command -v unzip >/dev/null 2>&1 || fail "needs unzip"
  work=$(mktemp -d)
  trap 'rm -rf "$work"' EXIT

  if [ -n "$url" ]; then
    :
  elif [ -z "$ref" ]; then
    url="https://gitea.seb5594.xyz/$REPOSITORY/releases/latest/download/$ASSET"
  else
    url="https://gitea.seb5594.xyz/$REPOSITORY/archive/$ref.zip"
  fi
  say "Downloading $url"
  download "$url" "$work/firmware.zip" || fail "download failed"
  unzip -q "$work/firmware.zip" -d "$work/unpacked"

  source_dir=$(find "$work/unpacked" -maxdepth 2 -type d -name "$FOLDER" | head -n 1)
  [ -n "$source_dir" ] || fail "no \"$FOLDER\" in the download"

  # Copied next to the old folder first: a full disk must not leave you without the firmware.
  fresh="$esphome_dir/.$FOLDER.new"
  rm -rf "$fresh"
  cp -R "$source_dir" "$fresh" || { rm -rf "$fresh"; fail "could not copy the firmware to $esphome_dir"; }
  rm -rf "${esphome_dir:?}/$FOLDER"
  mv "$fresh" "$esphome_dir/$FOLDER"
  say "Installed: $esphome_dir/$FOLDER ($(firmware_version "$esphome_dir"))"
  say "Next, list the devices:     $SELF list"
  say "Then create a device file:  $SELF new <article number or name> <device name>"
}

firmware_version() {
  sed -n 's/^ *firmware_version_base: *//p' "$1/$FOLDER/lib/core/firmware.yaml"
}

# Value of a substitution in a device file, "-" if it has none.
value_of() {
  value=$(sed -n "s/^  $2: *//p" "$1" | head -n 1)
  printf '%s\n' "${value:--}"
}

# Every device file as "<file>", sorted by article number.
device_files() {
  find "$esphome_dir/$FOLDER/devices" -name '*.yaml' | sort -t/ -k2
}

list_devices() {
  esphome_dir=$(find_esphome_dir)
  [ -d "$esphome_dir/$FOLDER" ] || fail "not installed yet, run without a command first"
  device_files | while read -r file; do
    title=$(basename "$file" .yaml)
    chip=$(sed -n 's#^ *device_chip: *\([a-z0-9]*\).*#\1#p; s#^ *board: !include .*/boards/\([a-z0-9]*\)\.yaml.*#\1#p' "$file" | head -n 1)
    case "$file" in */incomplete/*) note=" (unfinished)" ;; *) note="" ;; esac
    printf '%-9s %s%s\n' "${chip:-?}" "$title" "$note"
  done | sort -b -k2
}

# The device for an article number or a part of the file name ("skyscape").
# An exact article number wins, otherwise exactly one file has to match.
find_device() {
  exact=$(device_files | while read -r file; do
    case "$(basename "$file")" in "$1 - "*) printf '%s\n' "$file" ;; esac
  done)
  if [ -n "$exact" ]; then
    printf '%s\n' "$exact" | head -n 1
    return
  fi
  matches=$(device_files | while read -r file; do
    if basename "$file" | grep -qiF -- "$1"; then
      printf '%s\n' "$file"
    fi
  done)
  [ -n "$matches" ] || fail "no device matches \"$1\", see: $SELF list"
  if [ "$(printf '%s\n' "$matches" | wc -l)" -gt 1 ]; then
    printf '%s\n' "$matches" | while read -r file; do printf '  %s\n' "$(basename "$file" .yaml)" >&2; done
    fail "several devices match \"$1\", use the article number"
  fi
  printf '%s\n' "$matches"
}

new_device() {
  [ $# -eq 2 ] || fail "usage: new <article number or name> <device name>, e.g. new 3202087.2 kitchen-plug"
  name=$(printf '%s' "$2" | tr 'A-Z_ ' 'a-z--')
  case "$name" in
    "" | -* | *- | *[!a-z0-9-]*) fail "\"$2\" can not be a device name: use letters, digits and hyphens, e.g. kitchen-plug" ;;
  esac
  esphome_dir=$(find_esphome_dir)
  device=$(find_device "$1")
  title=$(basename "$device" .yaml)
  article=${title%% - *}
  target="$esphome_dir/$name.yaml"
  [ ! -e "$target" ] || fail "$target exists already"

  {
    say "# $title, created by install.sh."
    say ""
    say "packages:"
    say "  device: !include"
    say "    file: $FOLDER/device.yaml"
    say "    vars: { device: \"$article\" }"
    say ""
    say "substitutions:"
    say "  device_hostname: $name"
    say ""
    say "wifi:"
    say "  ssid: !secret wifi_ssid"
    say "  password: !secret wifi_password"
  } > "$target"
  say "Created $target for $title"
  grep -q '^wifi_ssid:' "$esphome_dir/secrets.yaml" 2>/dev/null \
    || say "Add wifi_ssid and wifi_password to $esphome_dir/secrets.yaml (ESPHome dashboard: Secrets)."
  say "Open the ESPHome dashboard and install it."
}

while [ $# -gt 0 ]; do
  case "$1" in
    --ref) ref=${2:?--ref needs a branch or tag}; shift 2 ;;
    --dir) dir=${2:?--dir needs a folder}; shift 2 ;;
    --url) url=${2:?--url needs an archive}; shift 2 ;;
    *) break ;;
  esac
done

case "${1:-install}" in
  install) install ;;
  list) list_devices ;;
  new) shift; new_device "$@" ;;
  *) fail "unknown command $1, use install, list or new" ;;
esac
