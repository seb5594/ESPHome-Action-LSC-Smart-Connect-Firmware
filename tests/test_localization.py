"""The translation tables of components/localization, built from lib/translations."""

import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "localization"

spec = importlib.util.spec_from_file_location("localization_translations", COMPONENT / "translations.py")
translations = importlib.util.module_from_spec(spec)
spec.loader.exec_module(translations)


class LanguagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.languages = translations.load_languages(translations.DEFAULT_TRANSLATIONS)

    def test_english_comes_first_and_has_no_table(self):
        code, name, table = self.languages[0]
        self.assertEqual((code, name, table), ("en", "English", []))

    def test_german_is_found_with_its_own_name(self):
        german = next(language for language in self.languages if language[0] == "de")
        self.assertEqual(german[1], "Deutsch")
        self.assertGreater(len(german[2]), 100)

    def test_tables_are_sorted_by_the_english_text_as_bytes(self):
        # The firmware searches them with strcmp.
        for code, _, table in self.languages:
            keys = [english.encode("utf-8") for english, _ in table]
            self.assertEqual(keys, sorted(keys), code)

    def test_known_names_are_translated(self):
        german = dict(next(language for language in self.languages if language[0] == "de")[2])
        self.assertEqual(german["WiFi Signal"], "WLAN-Signal")
        self.assertEqual(german["Firmware Language"], "Firmware-Sprache")

    def test_every_language_has_every_key_of_english(self):
        english = translations.read_strings(translations.DEFAULT_TRANSLATIONS / "en.yaml")
        for path in translations.DEFAULT_TRANSLATIONS.glob("*.yaml"):
            with self.subTest(language=path.stem):
                self.assertEqual(set(translations.read_strings(path)), set(english))

    def test_every_language_keeps_the_placeholders(self):
        english = translations.read_strings(translations.DEFAULT_TRANSLATIONS / "en.yaml")
        for path in sorted(translations.DEFAULT_TRANSLATIONS.glob("*.yaml")):
            strings = translations.read_strings(path)
            for key, text in english.items():
                with self.subTest(language=path.stem, key=key):
                    self.assertEqual(sorted(re.findall(r"\{\w+\}", str(strings[key]))),
                                     sorted(re.findall(r"\{\w+\}", str(text))))

    def test_only_the_texts_a_firmware_has_are_kept(self):
        class Lambda:
            value = 'return esphome::localization::tr("Searching…");'

        config = {"switch": [{"name": "Plug 2"}], "text_sensor": [{"name": "Uptime", "lambda": Lambda()}],
                  "esphome": {"name": "kitchen"}, "substitutions": {"lang_key_effect_rainbow": "Rainbow"}}
        table = [("Plug", "Steckdose"), ("Rainbow", "Regenbogen"), ("Searching…", "Suche…"), ("Uptime", "Laufzeit")]
        kept = translations.used_entries(table, translations.config_texts(config))
        self.assertEqual(kept, [("Plug", "Steckdose"), ("Searching…", "Suche…"), ("Uptime", "Laufzeit")])

    def test_a_text_two_keys_translate_differently_takes_the_first(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / "en.yaml").write_text("substitutions:\n  lang_key_a: Light\n  lang_key_b: Light\n", encoding="utf-8")
            (folder / "xx.yaml").write_text(
                "substitutions:\n  lang_key_a: Licht\n  lang_key_b: Leuchte\n  lang_key_language_name: Xx\n", encoding="utf-8"
            )
            _, name, table = translations.load_languages(folder)[1]
        self.assertEqual((name, table), ("Xx", [("Light", "Licht")]))


class CStringTest(unittest.TestCase):
    def test_quotes_backslashes_and_umlauts_are_escaped(self):
        backslash = chr(92)
        self.assertEqual(translations.c_string('a"b' + backslash + 'c'), '"a' + backslash + '"b' + backslash * 2 + 'c"')
        self.assertEqual(translations.c_string("ä"), '"' + backslash + '303' + backslash + '244"')

    def test_a_digit_after_an_escape_stays_a_digit(self):
        # Octal escapes have exactly three digits, so an umlaut followed by 1 can't swallow the 1.
        backslash = chr(92)
        self.assertEqual(translations.c_string("ä1"), '"' + backslash + '303' + backslash + '2441"')


if __name__ == "__main__":
    unittest.main()
