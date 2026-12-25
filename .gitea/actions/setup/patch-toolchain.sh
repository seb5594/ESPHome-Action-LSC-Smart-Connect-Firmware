#!/usr/bin/env bash
# The ARM toolchain of PlatformIO is built for glibc, the runner has musl
# (Alpine) with gcompat. gcompat lacks a few glibc functions that the
# libraries of the toolchain list, but the compiler never calls (e.g.
# obstack_vprintf in libgmp), and musl refuses to load a library with a symbol
# it can't find.
#
# This runs the compiler, reads the missing symbols from the error messages,
# builds a small library with empty functions of these names and makes the
# libraries that complain load it. Safe to run again, and when there is no
# toolchain yet.
set -u

# Only musl needs this: on a glibc system (Debian/Ubuntu job container) the toolchain runs as it is.
[ -f /etc/alpine-release ] || exit 0

apk add --no-cache patchelf build-base > /dev/null

stubs=/opt/lsc-glibc-stubs
mkdir -p "$stubs"

for toolchain in "$HOME"/.platformio/packages/toolchain-gccarmnoneeabi*; do
  [ -d "$toolchain" ] || continue
  gxx="$toolchain/bin/arm-none-eabi-g++"
  [ -x "$gxx" ] || continue

  for _ in $(seq 1 30); do
    # Compiling something runs cc1plus and the assembler with all their libraries.
    output="$(echo 'int main() { return 0; }' | "$gxx" -x c++ -c - -o /dev/null 2>&1)" && break
    line="$(printf '%s\n' "$output" | grep -m1 'Error relocating .*symbol not found' || true)"
    if [ -z "$line" ]; then
      echo "toolchain fails for another reason:"
      printf '%s\n' "$output" | head -5
      break
    fi
    # Error relocating /path/to/libgmp.so.10: obstack_vprintf: symbol not found
    library="$(printf '%s' "$line" | sed -E 's/^.*Error relocating ([^:]+): .*$/\1/')"
    symbol="$(printf '%s' "$line" | sed -E 's/^.*Error relocating [^:]+: ([^:]+): symbol not found.*$/\1/')"
    echo "missing: $symbol in $library"
    grep -qx "$symbol" "$stubs/symbols" 2> /dev/null || echo "$symbol" >> "$stubs/symbols"
    {
      echo '#include <stdlib.h>'
      while read -r name; do echo "void $name(void) { abort(); }"; done < "$stubs/symbols"
    } > "$stubs/stubs.c"
    gcc -shared -fPIC -o "$stubs/libglibcstubs.so" "$stubs/stubs.c"
    real="$(readlink -f "$library")"
    patchelf --print-needed "$real" | grep -q libglibcstubs || patchelf --add-needed "$stubs/libglibcstubs.so" "$real"
  done
done
