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
# Used by the Gitea workflows (release.yml, devices.yml), where TOKEN is the
# token of the run and API comes from the server URL.
set -eu

tag="$1"
folder="$2"
prerelease="${3:-false}"
title="${4:-$tag}"
text="${5:-}"

auth="Authorization: token $TOKEN"

# The download count of a file goes into the ledger before the file is deleted (download_stats.py): a file that
# is published again starts at 0 otherwise. A failure there never stops the publishing.
here="$(dirname "$0")"
retire() {
  python3 "$here/download_stats.py" retire --api "$API" --token "$TOKEN" --release-id "$id" --asset-id "$1" < /dev/null \
    || echo "download count of asset $1 not saved"
}

release="$(curl -fsS -H "$auth" "$API/releases/tags/$tag" || true)"
id="$(printf '%s' "$release" | jq -r '.id // empty' 2> /dev/null || true)"
if [ -z "$id" ]; then
  id="$(curl -fsS -X POST -H "$auth" -H 'Content-Type: application/json' \
    -d "$(jq -n --arg tag "$tag" --arg sha "$SHA" --arg title "$title" --arg text "$text" --argjson pre "$prerelease" \
      '{tag_name: $tag, target_commitish: $sha, name: $title, body: $text, prerelease: $pre}')" \
    "$API/releases" | jq -r .id)"
fi
echo "release $tag: id $id"

if [ -n "${REPLACE_PREFIX:-}" ]; then
  curl -fsS -H "$auth" "$API/releases/$id/assets"     | jq -r --arg prefix "$REPLACE_PREFIX" '.[] | select(.name | startswith($prefix)) | .id'     | while read -r old; do
        retire "$old"
        curl -fsS -X DELETE -H "$auth" "$API/releases/$id/assets/$old"
      done
fi

# The files of other versions of the same build: same name up to "-esphome-firmware-".
new_names="|$(find "$folder" -type f -exec basename {} \; | tr '\n' '|')"
find "$folder" -type f | sort | while read -r file; do
  name="$(basename "$file")"
  case "$name" in
    *-esphome-firmware-*)
      prefix="${name%%-esphome-firmware-*}-esphome-firmware-"
      curl -fsS -H "$auth" "$API/releases/$id/assets" \
        | jq -r --arg prefix "$prefix" --arg new "$new_names" \
            '.[] | . as $a | select(($a.name | startswith($prefix)) and (($new | contains("|" + $a.name + "|")) | not)) | $a.id' \
        | while read -r old; do
            retire "$old"
            curl -fsS -X DELETE -H "$auth" "$API/releases/$id/assets/$old"
          done
      ;;
  esac
done

find "$folder" -type f | sort | while read -r file; do
  name="$(basename "$file")"
  for old in $(curl -fsS -H "$auth" "$API/releases/$id/assets" | jq -r --arg name "$name" '.[] | select(.name == $name) | .id'); do
    retire "$old"
    curl -fsS -X DELETE -H "$auth" "$API/releases/$id/assets/$old"
  done
  echo "upload $name"
  curl -fsS -X POST -H "$auth" -F "attachment=@$file" "$API/releases/$id/assets?name=$name" > /dev/null
done
