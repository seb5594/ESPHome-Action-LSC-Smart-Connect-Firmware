#!/usr/bin/env bash
# Attaches the files of a folder to a release of this repository on Gitea, and
# creates the release (and its tag) when it isn't there yet. A file of the same
# name is replaced, so a rolling release always holds the latest build. The firmware
# of a device carries its version in the name (<...>-esphome-firmware-<version>.<suffix>);
# the files of an older version of the same build are removed, so only the latest
# stays.
#
#   TOKEN=... API=https://gitea/api/v1/repos/owner/repo SHA=<commit> \
#     scripts/publish_release.sh <tag> <folder> [prerelease: true|false] [title] [text]
#
# REPLACE_PREFIX=<prefix> also removes every file whose name starts with it, for
# files that were published under another name before.
#
# Used by the Gitea workflows (release.yml, dump.yml), where TOKEN is the token of
# the run and API comes from the server URL. Needs curl, jq and Python 3.
set -euo pipefail

tag="$1"
folder="$2"
prerelease="${3:-false}"
title="${4:-$tag}"
text="${5:-}"

here="$(dirname "$0")"

api() {  # <method> <path> [more arguments for curl]
  local method="$1" path="$2"
  shift 2
  curl -fsS -X "$method" -H "Authorization: token $TOKEN" "$@" "$API$path"
}

# The ids of the files in the release a jq filter selects.
assets() {  # <jq arguments> <filter>
  api GET "/releases/$id/assets" | jq -r "${@:1:$#-1}" ".[] | select(${*: -1}) | .id"
}

# Deletes the files whose ids come in, one per line. The download count of a file goes into the ledger first
# (download_stats.py): a file that is published again starts at 0 otherwise. A failure there never stops the publishing.
remove() {
  local old
  while read -r old; do
    python3 "$here/download_stats.py" retire --api "$API" --token "$TOKEN" --release-id "$id" --asset-id "$old" < /dev/null \
      || echo "download count of asset $old not saved"
    api DELETE "/releases/$id/assets/$old" < /dev/null
  done
}

id="$(api GET "/releases/tags/$tag" 2> /dev/null | jq -r '.id // empty' || true)"
if [ -z "$id" ]; then
  id="$(jq -n --arg tag "$tag" --arg sha "$SHA" --arg title "$title" --arg text "$text" --argjson pre "$prerelease" \
    '{tag_name: $tag, target_commitish: $sha, name: $title, body: $text, prerelease: $pre}' \
    | api POST "/releases" -H 'Content-Type: application/json' -d @- | jq -r '.id // empty')"
fi
[ -n "$id" ] || { echo "release $tag could not be created"; exit 1; }
echo "release $tag: id $id"

if [ -n "${REPLACE_PREFIX:-}" ]; then
  # shellcheck disable=SC2016  # variables of jq, not of the shell
  assets --arg prefix "$REPLACE_PREFIX" '.name | startswith($prefix)' | remove
fi

mapfile -t files < <(find "$folder" -type f | sort)
names="$(printf '%s\n' "${files[@]##*/}" | jq -R . | jq -cs .)"

# The files of other versions of the same build: same name up to "-esphome-firmware-".
for file in "${files[@]}"; do
  name="${file##*/}"
  case "$name" in
    *-esphome-firmware-*)
      # shellcheck disable=SC2016  # variables of jq, not of the shell
      assets --arg prefix "${name%%-esphome-firmware-*}-esphome-firmware-" --argjson new "$names" \
        '.name as $name | ($name | startswith($prefix)) and ($new | index($name) | not)' | remove
      ;;
  esac
done

for file in "${files[@]}"; do
  name="${file##*/}"
  # shellcheck disable=SC2016  # variables of jq, not of the shell
  assets --arg name "$name" '.name == $name' | remove
  echo "upload $name"
  api POST "/releases/$id/assets?name=$(jq -rn --arg name "$name" '$name | @uri')" -F "attachment=@$file" > /dev/null
done
