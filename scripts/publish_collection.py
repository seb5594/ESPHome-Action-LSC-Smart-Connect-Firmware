#!/usr/bin/env python3
"""Publishes the firmware of devices in the public Collection repository.

    publish_collection.py --api https://gitea/api/v1/repos/owner/repo --token ... \\
        --public https://gitea/owner/repo --files files/ --entries entries/
    publish_collection.py --api https://api.github.com/repos/owner/repo --token ... \\
        --public https://github.com/owner/repo --files files/ --entries entries/

Gitea or GitHub is told by the API address (forge.py).

For every entry (entries/<build>.json, written by collect_firmware.py --tag):

- a release with the tag of the device (<article>-<product name>), created when it isn't there; it holds the
  files of the latest version of that device only, older files are removed,
- the entry itself in manifest.json at the top of the repository (one commit for all entries of the run).

manifest.json is what the devices read: {"releases": ..., "devices": {"<build>": {...}}}, one line per device.
"""

import argparse
import base64
import json
import sys
import urllib.parse
from pathlib import Path

from collect_firmware import UPDATE_SUFFIX
import collection_readme
import download_stats
from download_stats import Api
from forge import forge_of

MANIFEST = "manifest.json"
BRANCH = "main"


def manifest_text(releases, devices):
    """manifest.json, one line per device so that a commit shows which devices changed."""
    lines = [json.dumps(devices[name], separators=(",", ":"), sort_keys=True) for name in sorted(devices)]
    body = ",\n".join(f"{json.dumps(name)}:{line}" for name, line in zip(sorted(devices), lines))
    return f'{{"releases":{json.dumps(releases)},\n"devices":{{\n{body}\n}}}}\n'


def merge(existing_text, releases, entries):
    """The text of manifest.json with the entries (build name -> entry) put in."""
    devices = {}
    if existing_text:
        devices = json.loads(existing_text).get("devices", {})
    devices.update(entries)
    return manifest_text(releases, devices)


def release_text(build, entry):
    title = f"{build} - {entry['name']}"
    body = (f"{entry['name']} ({entry['chip'].upper()}), version {entry['version']}. The files of the latest version; "
            f"the README of the repository says which file is flashed how.")
    return title, body


def read_file(api, path):
    """-> (text, sha) of a file of the repository, (None, None) when it isn't there."""
    current = api.call("GET", f"/contents/{urllib.parse.quote(path)}?ref={BRANCH}", allow_404=True)
    if current is None:
        return None, None
    return base64.b64decode(current["content"]).decode(), current["sha"]


def write_file(api, path, text, message, sha=None, branch=BRANCH):
    """One commit that creates the file, or changes it when sha (of the file as it is now) is given."""
    document = {"content": base64.b64encode(text.encode()).decode(), "message": message}
    if branch:
        document["branch"] = branch
    if sha:
        document["sha"] = sha
    api.json(forge_of(api).write_file_method(sha is not None), f"/contents/{urllib.parse.quote(path)}", document)


def ensure_branch(api):
    """A repository without a commit has no branch to release from: its first file starts it."""
    if api.call("GET", f"/branches/{BRANCH}", allow_404=True) is None:
        print(f"no branch {BRANCH} yet, the first commit starts it")
        write_file(api, "README.md", "# Firmware Collection\n", "Start the repository", branch=None)


def publish_release(api, build, entry, files):
    """Puts the files of a build into its release. Returns how many, 0 leaves the release as it is."""
    stem = entry["file"][: -len("." + UPDATE_SUFFIX)]
    mine = sorted(path for path in files if path.name.startswith(stem + "."))
    if not mine:
        return 0

    tag = entry["tag"]
    title, body = release_text(build, entry)
    release = api.call("GET", f"/releases/tags/{urllib.parse.quote(tag)}", allow_404=True)
    if release is None:
        release = api.json("POST", "/releases", {
            "tag_name": tag, "target_commitish": BRANCH, "name": title, "body": body, "prerelease": False})
    else:
        api.json("PATCH", f"/releases/{release['id']}", {"name": title, "body": body})

    # The release holds the latest version only: what is there goes, then the new files come.
    # Their download counts go into the ledger first (download_stats.py), a failure there never stops the publishing.
    try:
        download_stats.retire(api, release["id"])
    except (SystemExit, Exception) as error:  # noqa: BLE001
        print(f"  download counts not saved: {error}")
    for asset in release.get("assets", []):
        download_stats.delete_asset(api, release["id"], asset["id"])
    for path in mine:
        print(f"  upload {path.name}")
        download_stats.upload(api, release["id"], path.name, path.read_bytes(), "application/octet-stream")
    return len(mine)


def publish_manifest(api, public, entries):
    old, sha = read_file(api, MANIFEST)
    text = merge(old or "", f"{public}/releases", entries)
    if text == old:
        print("manifest.json is up to date")
        return text
    write_file(api, MANIFEST, text, "Firmware of " + ", ".join(sorted(entries))[:200], sha)
    print(f"manifest.json: {len(entries)} device(s) updated")
    return text


def publish_pages(api, public, manifest_text):
    """README.md, README.de.md and the page of every chip (collection_readme.py): only the files that changed are committed."""
    root = Path(__file__).resolve().parent.parent
    devices = json.loads((root / "docs" / "devices.json").read_text(encoding="utf-8"))
    heads = {lang: (root / "docs" / "collection" / f"head.{lang}.md").read_text(encoding="utf-8") for lang in ("en", "de")}
    pages = collection_readme.build(json.loads(manifest_text), devices, heads, public)
    changed = 0
    for path, text in sorted(pages.items()):
        old, sha = read_file(api, path)
        if old == text:
            continue
        write_file(api, path, text, f"Page {path}", sha)
        changed += 1
    print(f"pages: {changed} of {len(pages)} written")


def api_manifest(api):
    return read_file(api, MANIFEST)[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--api", required=True, help="API URL of the repository, .../api/v1/repos/owner/repo")
    parser.add_argument("--token", required=True)
    parser.add_argument("--public", required=True, help="the address devices use, https://host/owner/repo")
    parser.add_argument("--files", required=True)
    parser.add_argument("--entries", required=True)
    args = parser.parse_args(argv)

    api = Api(args.api, args.token)
    files = [path for path in Path(args.files).iterdir() if path.is_file()]
    entries = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted(Path(args.entries).glob("*.json"))}
    if not entries:
        print("nothing to publish")
        return 0

    ensure_branch(api)
    published = {}
    for build, entry in entries.items():
        print(f"{build}: release {entry['tag']}")
        if publish_release(api, build, entry, files) == 0:
            print(f"  no files for {build}, left out")
            continue
        published[build] = entry
    text = publish_manifest(api, args.public, published)
    try:
        publish_pages(api, args.public, text or api_manifest(api))
    except (SystemExit, Exception) as error:  # noqa: BLE001  the pages are a nicety, the firmware is published
        print(f"pages not written: {error}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
