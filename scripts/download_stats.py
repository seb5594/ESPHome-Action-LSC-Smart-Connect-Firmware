#!/usr/bin/env python3
"""How often the binaries of this project were downloaded from Gitea (or GitHub).

Gitea and GitHub count the downloads of every file of a release (`download_count` in the API). Two things would
make that number wrong over time, and this script takes care of both:

- A file that is published again under the same name starts at 0 (the workflows delete the old file
  and upload the new one, and the firmware of a device is replaced by every version). Before a file goes,
  `retire` adds its count to a ledger, the asset `retired-downloads.json` of the release `download-stats`.
- The numbers are spread over releases and over two repositories (this one and the public Collection).
  `report` adds everything up, with the ledger, sorted by what a file is.

    download_stats.py report --api https://gitea/api/v1/repos/owner/repo --token T --label "this repository" \\
                             --api https://gitea/api/v1/repos/owner/Collection --label Collection [--publish]
    download_stats.py retire --api .../repos/owner/repo --token T --release-id 12 --asset-id 345

`--publish` writes the report into the text of the release `download-stats` of the first repository, so it
can be read on the Releases page.

What the numbers are: downloads of a file, not people. Gitea cannot tell a person from a device that
updates itself, from a script or from the same person twice. The firmware of the devices is downloaded by
the devices (the "Firmware" update entity, the Action Smart-Home Custom Firmware installing a device), so those files count
every update of every device. The update manifests are only read by devices: they are shown apart.
"""

import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import forge

STATS_TAG = "download-stats"
LEDGER = "retired-downloads.json"

# Release of the update manifests: read by devices checking for updates, not downloads by people.
MANIFESTS_TAG = "manifests"

KINDS = [
    ("dump", "Dump firmware (diagnosis)"),
    ("dynamic", "Action Smart-Home Custom Firmware (detects the device)"),
    ("device", "Firmware of a device"),
    ("folder", "Firmware folder (install.sh, ESPHome dashboard)"),
    ("other", "Other files"),
    ("manifest", "Update checks of devices (manifests, no downloads by people)"),
]


class Api:
    """The API of one repository: .../api/v1/repos/owner/repo on Gitea, https://api.github.com/repos/owner/repo on GitHub"""

    def __init__(self, base, token=""):
        self.base = base.rstrip("/")
        self.token = token
        self.forge = forge.forge_for(self.base)

    def call(self, method, path, data=None, headers=None, allow_404=False, token=None):
        token = self.token if token is None else token
        # A path that is an address of its own (GitHub takes files on another host) is used as it is.
        url = path if path.startswith("https://") else f"{self.base}{path}"
        request = urllib.request.Request(url, data=data, method=method, headers={**self.forge.auth(token), **(headers or {})})
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                body = response.read()
        except urllib.error.HTTPError as error:
            if allow_404 and error.code == 404:
                return None
            if error.code == 401 and token and method == "GET":
                # A token that is not accepted: a public repository can be read without one.
                return self.call(method, path, data, headers, allow_404, token="")
            raise SystemExit(f"{method} {url}: {error.code} {error.read()[:300]!r}")
        return json.loads(body) if body else None

    def json(self, method, path, document, **options):
        return self.call(method, path, json.dumps(document).encode(), {"Content-Type": "application/json"}, **options)

    def download(self, tag, name):
        """The bytes of a release file, None when it isn't there. The address is the one of the API (inside the runner)."""
        url = self.forge.download_url(tag, name)
        header = self.forge.download_auth(self.token)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=header), timeout=300) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if error.code == 401 and self.token:
                # A token that is not accepted: try without one, a public repository can be read that way.
                try:
                    with urllib.request.urlopen(urllib.request.Request(url), timeout=300) as response:
                        return response.read()
                except urllib.error.HTTPError as again:
                    if again.code == 404:
                        return None
                    raise
            raise


def upload(api, release_id, name, content, content_type="application/json"):
    path, body, headers = forge.forge_of(api).upload_request(release_id, name, content, content_type)
    api.call("POST", path, body, headers)


def delete_asset(api, release_id, asset_id):
    api.call("DELETE", forge.forge_of(api).asset_path(release_id, asset_id))


# --- what a file is ----------------------------------------------------------------------------

def classify(name, tag=""):
    """-> (kind, what it belongs to): 'dump', 'bk7238' / 'device', '3207958-...' / ..."""
    if tag == MANIFESTS_TAG or name.endswith(".json") and not name.startswith("lsc-smart-dump"):
        return "manifest", name
    match = re.match(r"(?:action-)?(?:tuya|lsc-smart)-dump-firmware-([a-z0-9]+)\.", name)  # lsc-smart-...: the name until 2.0.2
    if match:
        return "dump", match.group(1)
    match = re.match(r"(?:action-)?lsc-smart-custom-firmware-([a-z0-9]+)\.", name)
    if match:
        return "dynamic", match.group(1)
    match = re.match(r"([a-z0-9]+)-([0-9].*?)-action-.*-esphome-firmware-", name)
    if match:
        return "device", match.group(2)
    if name.startswith("Action-LSC-Smart-Connect-Firmware") and name.endswith(".zip"):
        return "folder", "Action-LSC-Smart-Connect-Firmware"
    return "other", name


# --- the ledger ------------------------------------------------------------------------------

def load_ledger(api):
    content = api.download(STATS_TAG, LEDGER)
    return json.loads(content) if content else {}


def save_ledger(api, ledger):
    release = api.call("GET", f"/releases/tags/{STATS_TAG}", allow_404=True)
    if release is None:
        release = api.json("POST", "/releases", {
            "tag_name": STATS_TAG, "target_commitish": "main", "name": "Downloads", "prerelease": True,
            "body": "Downloads of the files of the releases (report.md of the workflow Download statistics)."})
    for asset in release.get("assets", []):
        if asset["name"] == LEDGER:
            delete_asset(api, release["id"], asset["id"])
    upload(api, release["id"], LEDGER, (json.dumps(ledger, indent=1, sort_keys=True) + "\n").encode())


def add_to_ledger(ledger, assets):
    """The downloads of files that are about to go (name -> count), added up."""
    for asset in assets:
        count = int(asset.get("download_count", 0) or 0)
        if count:
            ledger[asset["name"]] = ledger.get(asset["name"], 0) + count
    return ledger


def retire(api, release_id, asset_id=None):
    """Writes the counts of one file (or all files) of a release into the ledger, before they are deleted."""
    if asset_id is not None:
        assets = [api.call("GET", forge.forge_of(api).asset_path(release_id, asset_id))]
    else:
        assets = api.call("GET", f"/releases/{release_id}/assets") or []
    if not any(int(asset.get("download_count", 0) or 0) for asset in assets):
        return
    save_ledger(api, add_to_ledger(load_ledger(api), assets))


# --- the report ------------------------------------------------------------------------------

def list_releases(api):
    releases, page = [], 1
    while True:
        # limit is the page size for Gitea, per_page the one for GitHub.
        batch = api.call("GET", f"/releases?limit=50&per_page=50&page={page}") or []
        releases += batch
        if len(batch) < 50:
            return releases
        page += 1


def count_files(releases, ledger):
    """-> {file name: {"now": n, "retired": n, "release": tag, "kind": ..., "of": ...}}"""
    files = {}
    for release in releases:
        tag = release.get("tag_name", "")
        if tag == STATS_TAG or release.get("draft"):
            continue
        for asset in release.get("assets", []):
            kind, of = classify(asset["name"], tag)
            entry = files.setdefault(asset["name"], {"now": 0, "retired": 0, "release": tag, "kind": kind, "of": of})
            entry["now"] += int(asset.get("download_count", 0) or 0)
    for name, count in ledger.items():
        kind, of = classify(name)
        entry = files.setdefault(name, {"now": 0, "retired": 0, "release": "(replaced)", "kind": kind, "of": of})
        entry["retired"] += int(count)
    return files


def summarize(files):
    """-> {kind: {"total": n, "of": {what: n}}}"""
    kinds = {}
    for entry in files.values():
        kind = kinds.setdefault(entry["kind"], {"total": 0, "of": {}})
        number = entry["now"] + entry["retired"]
        kind["total"] += number
        kind["of"][entry["of"]] = kind["of"].get(entry["of"], 0) + number
    return kinds


def markdown(sources, today=None):
    """sources: [(label, files)] -> the text of the report"""
    today = today or datetime.date.today().isoformat()
    lines = [f"# Downloads of the binaries (as of {today})", "",
             "Downloads of a file, not people: a device that updates itself counts, and so does the same person twice.", ""]
    for label, files in sources:
        kinds = summarize(files)
        lines += [f"## {label}", "", "| What | Downloads |", "|---|---:|"]
        for key, title in KINDS:
            if key in kinds:
                lines.append(f"| {title} | {kinds[key]['total']} |")
        downloads = sum(k["total"] for key, k in kinds.items() if key != "manifest")
        lines += [f"| **All downloads** | **{downloads}** |", ""]
        for key, title in KINDS:
            if key in ("manifest", "other") or key not in kinds:
                continue
            lines += [f"### {title}", "", "| For | Downloads |", "|---|---:|"]
            for of, number in sorted(kinds[key]["of"].items(), key=lambda item: (-item[1], item[0])):
                lines.append(f"| {of} | {number} |")
            lines.append("")
        lines += ["<details><summary>Every file</summary>", "", "| File | Release | Now | Replaced files before |", "|---|---|---:|---:|"]
        for name, entry in sorted(files.items(), key=lambda item: (-(item[1]["now"] + item[1]["retired"]), item[0])):
            if entry["kind"] != "manifest":
                lines.append(f"| {name} | {entry['release']} | {entry['now']} | {entry['retired']} |")
        lines += ["", "</details>", ""]
    return "\n".join(lines)


def publish(api, text):
    release = api.call("GET", f"/releases/tags/{STATS_TAG}", allow_404=True)
    if release is None:
        api.json("POST", "/releases", {"tag_name": STATS_TAG, "target_commitish": "main", "name": "Downloads",
                                       "prerelease": True, "body": text})
    else:
        api.json("PATCH", f"/releases/{release['id']}", {"name": "Downloads", "body": text})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    report = sub.add_parser("report", help="adds up the downloads of one or more repositories")
    report.add_argument("--api", action="append", required=True, help="API URL of a repository, repeat for more")
    report.add_argument("--token", action="append", default=[], help="token for the API of the same position, '' for none")
    report.add_argument("--label", action="append", default=[], help="name of the repository in the report")
    report.add_argument("--out", help="also write the report to this file")
    report.add_argument("--publish", action="store_true", help="write the report into the release download-stats of the first repository")

    retire_parser = sub.add_parser("retire", help="saves the count of a file before it is deleted")
    retire_parser.add_argument("--api", required=True)
    retire_parser.add_argument("--token", default="")
    retire_parser.add_argument("--release-id", required=True, type=int)
    retire_parser.add_argument("--asset-id", type=int, help="one file, without it all files of the release")

    args = parser.parse_args(argv)
    if args.command == "retire":
        retire(Api(args.api, args.token), args.release_id, args.asset_id)
        return 0

    apis = [Api(url, args.token[i] if i < len(args.token) else "") for i, url in enumerate(args.api)]
    sources = []
    for i, api in enumerate(apis):
        label = args.label[i] if i < len(args.label) else api.base.rsplit("/", 1)[-1]
        try:
            sources.append((label, count_files(list_releases(api), load_ledger(api))))
        except SystemExit as error:
            print(f"{label}: left out of the report ({error})", file=sys.stderr)
    if not sources:
        return 1
    text = markdown(sources)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text)
    if args.publish:
        publish(apis[0], text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
