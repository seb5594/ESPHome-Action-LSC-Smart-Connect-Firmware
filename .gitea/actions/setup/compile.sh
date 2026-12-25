#!/usr/bin/env bash
# esphome compile <file>, on the Alpine runner: the toolchain of PlatformIO
# only exists after the first build has downloaded it, so a build that fails
# on it is patched (patch-toolchain.sh) and run once more.
set -u
here="$(dirname "$0")"
bash "$here/patch-toolchain.sh"
esphome compile "$1" && exit 0
echo "Build failed, patching the toolchain and trying again"
bash "$here/patch-toolchain.sh"
esphome compile "$1"
