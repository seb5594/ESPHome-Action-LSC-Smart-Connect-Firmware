"""Tests for "Action LSC Smart Connect Firmware/tools/bump_firmware_version.py". Run them with:

    python -m unittest discover -s tests
"""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent / "Action LSC Smart Connect Firmware"
sys.path.insert(0, str(PROJECT_DIR / "tools"))

import bump_firmware_version as bump  # noqa: E402


class FakeBuildEnvironment:
    """Stands in for the SCons environment PlatformIO passes to extra scripts."""

    def __init__(self):
        self.post_actions = {}

    def AddPostAction(self, target, action):  # noqa: N802 - name given by SCons
        self.post_actions[target] = action


class BumpVersionTest(unittest.TestCase):
    def test_patch_is_the_default(self):
        self.assertEqual(bump.bump_version("2.1.0"), "2.1.1")

    def test_patch_has_no_upper_limit_of_nine(self):
        self.assertEqual(bump.bump_version("2.1.9"), "2.1.10")
        self.assertEqual(bump.bump_version("2.1.99"), "2.1.100")

    def test_minor_resets_patch(self):
        self.assertEqual(bump.bump_version("2.1.7", "minor"), "2.2.0")

    def test_major_resets_minor_and_patch(self):
        self.assertEqual(bump.bump_version("2.1.7", "major"), "3.0.0")

    def test_rejects_versions_that_are_not_three_numbers(self):
        for version in ("2.1", "2.1.0.4", "2.x.0", "", "v2.1.0"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                bump.bump_version(version)

    def test_rejects_unknown_parts(self):
        with self.assertRaises(ValueError):
            bump.bump_version("2.1.0", "build")


class BumpFileTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "firmware.yaml"

    def write(self, text):
        with open(self.path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)

    def read(self):
        with open(self.path, encoding="utf-8", newline="") as handle:
            return handle.read()

    def test_only_the_version_changes(self):
        self.write(
            "substitutions:\n"
            "  firmware_project: esphome-action-lsc-smart-connect-firmware\n"
            "  firmware_version_base: 2.1.0\n"
            "  firmware_version: ${firmware_version_base}.${device_firmware_build}\n"
        )

        self.assertEqual(bump.bump_file(self.path), ("2.1.0", "2.1.1"))
        self.assertEqual(
            self.read(),
            "substitutions:\n"
            "  firmware_project: esphome-action-lsc-smart-connect-firmware\n"
            "  firmware_version_base: 2.1.1\n"
            "  firmware_version: ${firmware_version_base}.${device_firmware_build}\n",
        )

    def test_counts_up_on_every_call(self):
        self.write("firmware_version_base: 2.1.0\n")

        for expected in ("2.1.1", "2.1.2", "2.1.3"):
            self.assertEqual(bump.bump_file(self.path)[1], expected)

    def test_keeps_quotes_and_trailing_comment(self):
        self.write("  firmware_version_base: \"2.1.0\"   # bumped by the build\n")

        bump.bump_file(self.path)

        self.assertEqual(self.read(), "  firmware_version_base: \"2.1.1\"   # bumped by the build\n")

    def test_keeps_windows_line_endings(self):
        self.write("a: 1\r\nfirmware_version_base: 2.1.0\r\nb: 2\r\n")

        bump.bump_file(self.path)

        self.assertEqual(self.read(), "a: 1\r\nfirmware_version_base: 2.1.1\r\nb: 2\r\n")

    def test_dry_run_does_not_write(self):
        self.write("firmware_version_base: 2.1.0\n")

        self.assertEqual(bump.bump_file(self.path, dry_run=True), ("2.1.0", "2.1.1"))
        self.assertEqual(self.read(), "firmware_version_base: 2.1.0\n")

    def test_leaves_no_temporary_files_behind(self):
        self.write("firmware_version_base: 2.1.0\n")

        bump.bump_file(self.path)

        self.assertEqual([item.name for item in self.path.parent.iterdir()], ["firmware.yaml"])

    def test_missing_version_is_an_error(self):
        self.write("substitutions:\n  something: else\n")

        with self.assertRaises(bump.VersionFileError):
            bump.bump_file(self.path)

    def test_two_versions_are_an_error(self):
        self.write("firmware_version_base: 2.1.0\nfirmware_version_base: 2.1.1\n")

        with self.assertRaises(bump.VersionFileError):
            bump.bump_file(self.path)

    def test_a_commented_out_version_is_ignored(self):
        self.write("# firmware_version_base: 1.0.0\nfirmware_version_base: 2.1.0\n")

        self.assertEqual(bump.bump_file(self.path), ("2.1.0", "2.1.1"))
        self.assertEqual(self.read(), "# firmware_version_base: 1.0.0\nfirmware_version_base: 2.1.1\n")


class ProjectFileTest(unittest.TestCase):
    def test_real_firmware_yaml_has_a_version_the_script_understands(self):
        old, new = bump.bump_file(PROJECT_DIR / bump.VERSION_FILE, dry_run=True)

        self.assertEqual(bump.bump_version(old), new)


class LocateVersionFileTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.project = Path(self.directory.name) / "esphome-action-lsc-smart-connect-firmware"
        (self.project / "lib" / "core").mkdir(parents=True)
        self.version_file = self.project / bump.VERSION_FILE
        self.version_file.write_text("firmware_version_base: 2.1.0\n")

    def test_project_dir_is_found(self):
        environ = {bump.ENV_PROJECT_DIR: str(self.project)}

        self.assertEqual(bump.locate_version_file(environ), self.version_file)

    def test_surrounding_whitespace_is_ignored(self):
        environ = {bump.ENV_PROJECT_DIR: f"  {self.project}\n"}

        self.assertEqual(bump.locate_version_file(environ), self.version_file)

    def test_nothing_configured(self):
        self.assertIsNone(bump.locate_version_file({}))
        self.assertIsNone(bump.locate_version_file({bump.ENV_PROJECT_DIR: "  "}))

    def test_folder_without_version_file(self):
        environ = {bump.ENV_PROJECT_DIR: self.directory.name}

        self.assertIsNone(bump.locate_version_file(environ))


class BuildStepTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.project = Path(self.directory.name) / "project"
        (self.project / "lib" / "core").mkdir(parents=True)
        self.version_file = self.project / bump.VERSION_FILE
        self.version_file.write_text("firmware_version_base: 2.1.0\n")
        self.environ = {bump.ENV_PROJECT_DIR: str(self.project)}

    def run_step(self, environ):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            bump.bump_after_build(environ)
        return output.getvalue()

    def test_counts_the_version_up_and_says_so(self):
        output = self.run_step(self.environ)

        self.assertEqual(self.version_file.read_text(), "firmware_version_base: 2.1.1\n")
        self.assertIn("2.1.0 -> 2.1.1", output)

    def test_can_be_switched_off(self):
        output = self.run_step({**self.environ, bump.ENV_SKIP: "1"})

        self.assertEqual(self.version_file.read_text(), "firmware_version_base: 2.1.0\n")
        self.assertIn("skipped", output)

    def test_unknown_project_is_reported_not_raised(self):
        output = self.run_step({})

        self.assertIn("skipped", output)
        self.assertIn(bump.ENV_PROJECT_DIR, output)

    def test_broken_version_file_does_not_fail_the_build(self):
        self.version_file.write_text("nothing useful in here\n")

        output = self.run_step(self.environ)

        self.assertIn("failed", output)

    def test_is_registered_for_the_linked_firmware(self):
        environment = FakeBuildEnvironment()

        bump.register_build_step(environment)

        self.assertEqual(list(environment.post_actions), ["$PROGPATH"])

        # PlatformIO calls the registered action with (source, target, env).
        previous = dict(os.environ)
        os.environ.update(self.environ)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(previous)))
        with contextlib.redirect_stdout(io.StringIO()):
            environment.post_actions["$PROGPATH"]([], [], environment)

        self.assertEqual(self.version_file.read_text(), "firmware_version_base: 2.1.1\n")


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "firmware.yaml"
        self.path.write_text("firmware_version_base: 2.1.0\n")

    def run_main(self, *arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = bump.main(["--file", str(self.path), *arguments])
        return code, output.getvalue()

    def test_default_is_patch(self):
        code, output = self.run_main()

        self.assertEqual(code, 0)
        self.assertIn("2.1.0 -> 2.1.1", output)
        self.assertEqual(self.path.read_text(), "firmware_version_base: 2.1.1\n")

    def test_minor(self):
        self.run_main("--part", "minor")

        self.assertEqual(self.path.read_text(), "firmware_version_base: 2.2.0\n")

    def test_dry_run(self):
        code, output = self.run_main("--dry-run")

        self.assertEqual(code, 0)
        self.assertIn("(dry run)", output)
        self.assertEqual(self.path.read_text(), "firmware_version_base: 2.1.0\n")

    def test_missing_file_is_an_error_code(self):
        self.path.unlink()

        code, output = self.run_main()

        self.assertEqual(code, 1)
        self.assertIn("error", output)


if __name__ == "__main__":
    unittest.main()
