#!/bin/sh
# Installs the firmware folder into your ESPHome configuration and creates
# device files, for the Terminal app of Home Assistant or any Linux shell.
#
#   curl -fsSL https://raw.githubusercontent.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/main/install.sh | sh
#       install or update "Action LSC Smart Connect Firmware" (latest release)
#
#   ... | sh -s -- list
#       list the devices: article number, chip and name
#
#   ... | sh -s -- new 3202087.2 kitchen-plug
#       create kitchen-plug.yaml for the device with that article number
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
SELF="curl -fsSL https://raw.githubusercontent.com/$REPOSITORY/main/install.sh | sh -s --"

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

# Without a ref: the archive of the latest release, which uses the components
# from the folder itself. With a ref: the GitHub archive of that branch or tag.
install() {
  esphome_dir=$(find_esphome_dir)
  command -v unzip >/dev/null 2>&1 || fail "needs unzip"
  work=$(mktemp -d)
  trap 'rm -rf "$work"' EXIT

  if [ -n "$url" ]; then
    :
  elif [ -z "$ref" ]; then
    url="https://github.com/$REPOSITORY/releases/latest/download/$ASSET"
  else
    url="https://github.com/$REPOSITORY/archive/$ref.zip"
  fi
  say "Downloading $url"
  download "$url" "$work/firmware.zip" || fail "download failed"
  unzip -q "$work/firmware.zip" -d "$work/unpacked"

  source_dir=$(find "$work/unpacked" -maxdepth 2 -type d -name "$FOLDER" | head -n 1)
  [ -n "$source_dir" ] || fail "no \"$FOLDER\" in the download"
  use_local_components "$source_dir/lib/core/firmware.yaml"

  rm -rf "${esphome_dir:?}/$FOLDER"
  mv "$source_dir" "$esphome_dir/$FOLDER"
  say "Installed: $esphome_dir/$FOLDER ($(firmware_version "$esphome_dir"))"
  say "Next, list the devices:     $SELF list"
  say "Then create a device file:  $SELF new <article number> <device name>"
}

# The components come from the folder next to the device files, so a build
# works without GitHub.
use_local_components() {
  awk -v folder="$FOLDER" '
    /^  firmware_components_source:/ { print "  firmware_components_source: " folder "/components"; skip = 1; next }
    skip && /^    / { next }
    { skip = 0; print }
  ' "$1" > "$1.new" && mv "$1.new" "$1"
}

firmware_version() {
  sed -n 's/^ *firmware_version_base: *//p' "$1/$FOLDER/lib/core/firmware.yaml"
}

# Value of a substitution in a device file, "-" if it has none.
value_of() {
  value=$(sed -n "s/^  $2: *//p" "$1" | head -n 1)
  printf '%s\n' "${value:--}"
}

list_devices() {
  esphome_dir=$(find_esphome_dir)
  [ -d "$esphome_dir/$FOLDER" ] || fail "not installed yet, run without a command first"
  find "$esphome_dir/$FOLDER/devices" -name '*.yaml' | sort | while read -r file; do
    article=$(basename "$file" .yaml)
    chip=$(sed -n 's#^ *board: !include .*/boards/\([a-z0-9]*\)\.yaml.*#\1#p' "$file")
    case "$file" in */incomplete/*) note=" (unfinished)" ;; *) note="" ;; esac
    printf '%-12s %-9s %s%s\n' "$article" "${chip:-?}" "$(value_of "$file" device_product_name)" "$note"
  done | sort
}

new_device() {
  [ $# -eq 2 ] || fail "usage: new <article number> <device name>, e.g. new 3202087.2 kitchen-plug"
  article=$1
  name=$(printf '%s' "$2" | tr 'A-Z_ ' 'a-z--')
  esphome_dir=$(find_esphome_dir)
  device=$(find "$esphome_dir/$FOLDER/devices" -name "$article.yaml" | head -n 1)
  [ -n "$device" ] || fail "no device $article, see: $SELF list"
  target="$esphome_dir/$name.yaml"
  [ ! -e "$target" ] || fail "$target exists already"

  {
    say "# $(value_of "$device" device_product_name) ($article), created by install.sh."
    say ""
    say "packages:"
    say "  device: !include ${device#"$esphome_dir/"}"
    say ""
    say "substitutions:"
    say "  device_hostname: $name"
    say ""
    say "wifi:"
    say "  ssid: !secret wifi_ssid"
    say "  password: !secret wifi_password"
  } > "$target"
  say "Created $target"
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
