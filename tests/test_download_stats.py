import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import download_stats  # noqa: E402

DEVICE = "bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.2.2-by-seb5594.esphome-ota.uf2"
VARIANT = "bk7231t-2578685-bk7231t-action-lsc-smart-plug-esphome-firmware-2.0.2.1-by-seb5594.esphome-ota.uf2"


class FakeApi:
    """The parts of the API the ledger uses, in memory."""

    def __init__(self, ledger=None, assets=None):
        self.ledger = ledger
        self.assets = assets or []
        self.uploaded = []
        self.deleted = []
        self.created = []

    def download(self, tag, name):
        return None if self.ledger is None else json.dumps(self.ledger).encode()

    def call(self, method, path, data=None, headers=None, allow_404=False):
        if method == "GET" and path.startswith("/releases/tags/"):
            return {"id": 7, "assets": [{"id": 70, "name": download_stats.LEDGER}]} if self.ledger is not None else None
        if method == "GET" and path.endswith("/assets"):
            return self.assets
        if method == "GET" and "/assets/" in path:
            asset_id = int(path.rsplit("/", 1)[1])
            return next(asset for asset in self.assets if asset["id"] == asset_id)
        if method == "DELETE":
            self.deleted.append(path)
            return None
        if method == "POST" and "/assets" in path:
            self.uploaded.append((path, data))
            return None
        raise AssertionError(f"unexpected call {method} {path}")

    def json(self, method, path, document, **options):
        self.created.append((method, path, document))
        return {"id": 7, "assets": []}


class AnonymousRetryTest(unittest.TestCase):
    def test_a_token_that_is_not_accepted_falls_back_to_no_token(self):
        import io
        import urllib.error
        import unittest.mock as mock

        seen = []

        def fake_urlopen(request, timeout=0):
            seen.append(request.get_header("Authorization"))
            if request.get_header("Authorization"):
                raise urllib.error.HTTPError(request.full_url, 401, "no", {}, io.BytesIO(b"{}"))
            return io.BytesIO(b"[]")

        with mock.patch.object(download_stats.urllib.request, "urlopen", fake_urlopen):
            result = download_stats.Api("https://x/api/v1/repos/o/r", "bad").call("GET", "/releases?limit=50&page=1")
        self.assertEqual(result, [])
        self.assertEqual(seen, ["token bad", None])


class DownloadTest(unittest.TestCase):
    def test_a_missing_ledger_is_none_also_after_the_anonymous_retry(self):
        import io
        import urllib.error
        import unittest.mock as mock

        def fake_urlopen(request, timeout=0):
            code = 401 if request.get_header("Authorization") else 404
            raise urllib.error.HTTPError(request.full_url, code, "no", {}, io.BytesIO(b"{}"))

        with mock.patch.object(download_stats.urllib.request, "urlopen", fake_urlopen):
            api = download_stats.Api("https://x/api/v1/repos/o/r", "bad")
            self.assertIsNone(api.download("download-stats", "retired-downloads.json"))
            self.assertEqual(download_stats.load_ledger(api), {})


class ClassifyTest(unittest.TestCase):
    def test_what_a_file_is(self):
        self.assertEqual(download_stats.classify("tuya-dump-firmware-bk7238.esphome-ota.uf2"), ("dump", "bk7238"))
        self.assertEqual(download_stats.classify("tuya-dump-firmware-ln882h.tuya-cloudcutter-ota.ug.bin"), ("dump", "ln882h"))
        # the name until 2.0.2 is still a dump firmware (its downloads stay counted)
        self.assertEqual(download_stats.classify("lsc-smart-dump-firmware-bk7238.esphome-ota.uf2"), ("dump", "bk7238"))
        self.assertEqual(download_stats.classify("action-lsc-smart-custom-firmware-bk7231n.esphome-ota.uf2"), ("dynamic", "bk7231n"))
        self.assertEqual(download_stats.classify("lsc-smart-custom-firmware-bk7238.openbeken-ota.rbl"), ("dynamic", "bk7238"))
        self.assertEqual(download_stats.classify(DEVICE), ("device", "3207958"))
        self.assertEqual(download_stats.classify(VARIANT), ("device", "2578685-bk7231t"))
        self.assertEqual(download_stats.classify("Action-LSC-Smart-Connect-Firmware.zip")[0], "folder")
        self.assertEqual(download_stats.classify("README.txt"), ("other", "README.txt"))

    def test_manifests_are_no_downloads_by_people(self):
        self.assertEqual(download_stats.classify("action-lsc-smart-custom-firmware-bk7238.json", "manifests")[0], "manifest")
        self.assertEqual(download_stats.classify("manifest.json")[0], "manifest")


class LedgerTest(unittest.TestCase):
    def test_counts_are_added_up(self):
        ledger = download_stats.add_to_ledger({"a": 2}, [{"name": "a", "download_count": 3}, {"name": "b", "download_count": 4},
                                                         {"name": "c", "download_count": 0}])
        self.assertEqual(ledger, {"a": 5, "b": 4})

    def test_retire_one_file_keeps_the_old_counts(self):
        api = FakeApi(ledger={"x": 10}, assets=[{"id": 5, "name": "x", "download_count": 3}])
        download_stats.retire(api, 1, 5)
        self.assertEqual(len(api.uploaded), 1)
        saved = json.loads(api.uploaded[0][1].split(b"\r\n\r\n", 1)[1].rsplit(b"\r\n--", 1)[0])
        self.assertEqual(saved, {"x": 13})
        self.assertEqual(api.deleted, ["/releases/7/assets/70"])  # the old ledger goes

    def test_nothing_is_written_for_a_file_nobody_downloaded(self):
        api = FakeApi(ledger={}, assets=[{"id": 5, "name": "x", "download_count": 0}])
        download_stats.retire(api, 1, 5)
        self.assertEqual(api.uploaded, [])

    def test_first_time_the_release_and_the_ledger_are_created(self):
        api = FakeApi(ledger=None, assets=[{"id": 5, "name": "x", "download_count": 2}])
        download_stats.retire(api, 1)
        self.assertEqual(api.created[0][0:2], ("POST", "/releases"))
        self.assertEqual(len(api.uploaded), 1)


class ReportTest(unittest.TestCase):
    RELEASES = [
        {"tag_name": "v2.0.2", "assets": [
            {"name": "tuya-dump-firmware-bk7238.esphome-ota.uf2", "download_count": 6},
            {"name": "action-lsc-smart-custom-firmware-bk7238.esphome-ota.uf2", "download_count": 4},
        ]},
        {"tag_name": "3207958-lsc-battletron-light-bar", "assets": [{"name": DEVICE, "download_count": 11}]},
        {"tag_name": "manifests", "assets": [{"name": "action-lsc-smart-custom-firmware-bk7238.json", "download_count": 500}]},
        {"tag_name": "download-stats", "assets": [{"name": download_stats.LEDGER, "download_count": 99}]},
        {"tag_name": "v-draft", "draft": True, "assets": [{"name": "tuya-dump-firmware-bk7231n.esphome-ota.uf2", "download_count": 50}]},
    ]

    def test_files_are_counted_with_the_ledger(self):
        files = download_stats.count_files(self.RELEASES, {DEVICE: 9, "tuya-dump-firmware-bk7238.esphome-ota.uf2": 1})
        self.assertEqual(files[DEVICE]["now"] + files[DEVICE]["retired"], 20)
        dump = files["tuya-dump-firmware-bk7238.esphome-ota.uf2"]
        self.assertEqual((dump["now"], dump["retired"]), (6, 1))
        self.assertNotIn(download_stats.LEDGER, files)
        self.assertNotIn("tuya-dump-firmware-bk7231n.esphome-ota.uf2", files)  # a draft

    def test_a_replaced_file_that_is_gone_still_counts(self):
        files = download_stats.count_files([], {"tuya-dump-firmware-bk7238.esphome-ota.uf2": 7})
        self.assertEqual(download_stats.summarize(files)["dump"]["total"], 7)

    def test_report_leaves_the_manifests_out_of_the_total(self):
        files = download_stats.count_files(self.RELEASES, {})
        text = download_stats.markdown([("Test", files)], today="2026-10-28")
        self.assertIn("| Dump firmware (diagnosis) | 6 |", text)
        self.assertIn("| Firmware of a device | 11 |", text)
        self.assertIn("| **All downloads** | **21** |", text)
        self.assertIn("(as of 2026-10-28)", text)
        self.assertIn("| 3207958 | 11 |", text)


if __name__ == "__main__":
    unittest.main()
