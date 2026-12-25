import base64
import io
import json
import sys
import tempfile
import unittest
import unittest.mock as mock
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import download_stats  # noqa: E402
import forge  # noqa: E402
import publish_collection  # noqa: E402

GITHUB = "https://api.github.com/repos/o/r"
GITEA = "https://gitea.example/api/v1/repos/o/r"
FILE = "bk7231n-3202087-action-plug-esphome-firmware-2.0.3.1-by-seb5594.esphome-ota.uf2"
ENTRY = {"name": "Plug", "version": "2.0.3.1", "chip": "bk7231n", "tag": "3202087-plug", "file": FILE, "md5": "ab"}


class ForgeTest(unittest.TestCase):
    def test_the_forge_is_told_by_the_api_address(self):
        self.assertEqual(forge.forge_for(GITHUB).name, "GitHub")
        self.assertEqual(forge.forge_for(GITEA).name, "Gitea")

    def test_github_takes_a_file_as_plain_bytes_on_its_upload_host(self):
        path, body, headers = forge.forge_for(GITHUB).upload_request(5, "a b.bin", b"data", "application/octet-stream")
        self.assertEqual(path, "https://uploads.github.com/repos/o/r/releases/5/assets?name=a%20b.bin")
        self.assertEqual((body, headers), (b"data", {"Content-Type": "application/octet-stream"}))

    def test_gitea_takes_a_file_as_a_form(self):
        path, body, headers = forge.forge_for(GITEA).upload_request(5, "a.bin", b"data", "application/octet-stream")
        self.assertEqual(path, "/releases/5/assets?name=a.bin")
        self.assertIn(b'filename="a.bin"', body)
        self.assertTrue(headers["Content-Type"].startswith("multipart/form-data"))

    def test_a_file_is_deleted_by_its_own_id_on_github(self):
        self.assertEqual(forge.forge_for(GITHUB).asset_path(5, 9), "/releases/assets/9")
        self.assertEqual(forge.forge_for(GITEA).asset_path(5, 9), "/releases/5/assets/9")

    def test_github_only_knows_put_to_write_a_file(self):
        self.assertEqual(forge.forge_for(GITHUB).write_file_method(False), "PUT")
        self.assertEqual(forge.forge_for(GITEA).write_file_method(False), "POST")
        self.assertEqual(forge.forge_for(GITEA).write_file_method(True), "PUT")

    def test_download_address_and_no_token_for_the_other_host(self):
        github = forge.forge_for(GITHUB)
        self.assertEqual(github.download_url("t", "f.bin"), "https://github.com/o/r/releases/download/t/f.bin")
        self.assertEqual(github.download_auth("secret"), {})
        self.assertEqual(forge.forge_for(GITEA).download_url("t", "f.bin"), "https://gitea.example/o/r/releases/download/t/f.bin")


class FakeGitHub:
    """The calls of publish_collection.py against GitHub, answered in memory."""

    def __init__(self, files=None, assets=None):
        self.files = {} if files is None else files  # None: a repository without a commit
        self.branch = files is not None
        self.releases = {}
        self.next_id = 100
        self.assets = assets or {}  # release id -> [asset]
        self.requests = []

    def urlopen(self, request, timeout=0):
        method, url = request.get_method(), request.full_url
        self.requests.append((method, url))
        if url.startswith("https://github.com/"):  # a release file: the ledger is not there yet
            return self.reply(404)
        path = url.split("/repos/o/r", 1)[1]
        body = json.loads(request.data) if request.data and request.get_header("Content-type") == "application/json" else None
        if path.startswith("/branches/"):
            return self.reply(200, {}) if self.branch else self.reply(404)
        if path.startswith("/contents/"):
            return self.contents(method, path.split("?")[0][len("/contents/"):], body)
        if method == "GET" and path.startswith("/releases/tags/"):
            return self.reply(200, self.releases[path.rsplit("/", 1)[1]]) if path.rsplit("/", 1)[1] in self.releases else self.reply(404)
        if method == "POST" and path == "/releases":
            release = {"id": self.next_id, "tag_name": body["tag_name"], "assets": []}
            self.next_id += 1
            self.releases[body["tag_name"]] = release
            self.assets[release["id"]] = []
            return self.reply(201, release)
        if method == "PATCH":
            return self.reply(200, {})
        if method == "GET" and path.endswith("/assets"):
            return self.reply(200, self.assets.get(int(path.split("/")[2]), []))
        if method == "DELETE" and path.startswith("/releases/assets/"):
            gone = int(path.rsplit("/", 1)[1])
            for assets in self.assets.values():
                assets[:] = [a for a in assets if a["id"] != gone]
            return self.reply(204)
        if method == "POST" and "/assets?name=" in path:
            release_id = int(path.split("/")[2])
            self.assets.setdefault(release_id, []).append({"id": self.next_id, "name": path.split("name=")[1], "size": len(request.data)})
            self.next_id += 1
            return self.reply(201, {})
        raise AssertionError(f"unexpected {method} {url}")

    def contents(self, method, name, body):
        if method == "GET":
            if name not in self.files:
                return self.reply(404)
            return self.reply(200, {"content": base64.encodebytes(self.files[name].encode()).decode(), "sha": f"sha-{name}"})
        # GitHub: PUT for a new and for a changed file; a file that exists needs its sha, a repository without a commit no branch.
        assert method == "PUT", "GitHub creates files with PUT"
        assert (name in self.files) == ("sha" in body), "sha belongs to a file that exists"
        assert self.branch or "branch" not in body, "a repository without a commit has no branch to name"
        self.files[name] = base64.b64decode(body["content"]).decode()
        self.branch = True
        return self.reply(201, {})

    @staticmethod
    def reply(status, document=None):
        if status >= 400:
            raise urllib.error.HTTPError("https://api.github.com", status, "no", {}, io.BytesIO(b"{}"))
        return io.BytesIO(json.dumps(document).encode() if document is not None else b"")


class PublishToGitHubTest(unittest.TestCase):
    def publish(self, github):
        with tempfile.TemporaryDirectory() as folder:
            files, entries = Path(folder, "files"), Path(folder, "entries")
            files.mkdir()
            entries.mkdir()
            (files / FILE).write_bytes(b"firmware")
            (entries / "3202087.json").write_text(json.dumps(ENTRY))
            with mock.patch.object(download_stats.urllib.request, "urlopen", github.urlopen):
                publish_collection.main(["--api", GITHUB, "--token", "t", "--public", "https://github.com/o/r",
                                         "--files", str(files), "--entries", str(entries)])

    def test_an_empty_repository_gets_its_release_manifest_and_pages(self):
        github = FakeGitHub()
        self.publish(github)
        self.assertIn("3202087", json.loads(github.files["manifest.json"])["devices"])
        self.assertIn("https://github.com/o/r/releases/download/3202087-plug/", github.files["bk7231n/README.md"])
        self.assertIn("counted by GitHub", github.files["README.md"])
        self.assertIn("https://github.com/o/r/blob/main/manifest.json", github.files["README.md"])
        self.assertEqual([a["name"] for a in github.assets[100]], [FILE])
        self.assertIn(("POST", f"https://uploads.github.com/repos/o/r/releases/100/assets?name={FILE}"), github.requests)

    def test_a_new_version_replaces_the_file_and_saves_its_download_count(self):
        github = FakeGitHub(files={"README.md": "x"})
        github.releases["3202087-plug"] = {"id": 7, "tag_name": "3202087-plug", "assets": [{"id": 70, "name": FILE}]}
        github.assets[7] = [{"id": 70, "name": FILE, "download_count": 4}]
        self.publish(github)
        self.assertEqual([a["name"] for a in github.assets[7]], [FILE])
        self.assertNotIn(70, [a["id"] for a in github.assets[7]])
        ledger = next(a for a in github.assets[github.releases["download-stats"]["id"]] if a["name"] == download_stats.LEDGER)
        self.assertGreater(ledger["size"], 0)


if __name__ == "__main__":
    unittest.main()
