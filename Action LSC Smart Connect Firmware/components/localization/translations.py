"""Reads the translation files (lib/translations/<code>.yaml) into the tables the firmware holds.

Kept free of ESPHome imports so the tests can load it.
"""

from pathlib import Path

import yaml

# The key of a translation file that holds the name of the language itself.
LANGUAGE_NAME_KEY = "lang_key_language_name"

# lib/translations next to components/ in this project.
DEFAULT_TRANSLATIONS = Path(__file__).resolve().parents[2] / "lib" / "translations"


def translations_dir(configured=None, config_dir=None):
    """The folder with the translation files: `configured` (relative to the ESPHome folder) or the project's."""
    if not configured:
        return DEFAULT_TRANSLATIONS
    return Path(config_dir or ".") / configured


def language_names(configured=None, config_dir=None):
    return [name for _, name, _ in load_languages(translations_dir(configured, config_dir))]


def read_strings(path):
    with open(path, encoding="utf-8") as file:
        return (yaml.safe_load(file) or {}).get("substitutions", {})


def load_languages(directory):
    """-> [(code, name, [(english, translated), ...] sorted by english)], English first.

    The translation files are the ones that fill the ${lang_key_...} texts of
    the YAML at compile time: English is the original, a text that is the same
    in a language needs no entry. A text that two keys translate differently
    ("Light") takes the first translation.
    """
    english = read_strings(directory / "en.yaml")
    languages = [("en", str(english.get(LANGUAGE_NAME_KEY, "English")), [])]
    for path in sorted(directory.glob("*.yaml")):
        code = path.stem
        if code == "en":
            continue
        strings = read_strings(path)
        table = {}
        for key, original in english.items():
            translated = strings.get(key)
            if translated is None or key == LANGUAGE_NAME_KEY:
                continue
            original, translated = str(original), str(translated)
            if translated != original:
                table.setdefault(original, translated)
        languages.append((code, str(strings.get(LANGUAGE_NAME_KEY, code)), sorted(table.items())))
    return languages


# Kept in the configuration by ESPHome, but only a list of every text the project has: none of it reaches the
# firmware unless a name or a lambda uses it, and those are found where they are used.
IGNORED_SECTIONS = ("substitutions",)


def config_texts(node, texts=None):
    """Every text of a configuration: strings, and the code of lambdas (the texts tr() gets are literals there)."""
    texts = [] if texts is None else texts
    if isinstance(node, str):
        texts.append(node)
    elif isinstance(node, dict):
        for key, value in node.items():
            if key in IGNORED_SECTIONS:
                continue
            config_texts(key, texts)
            config_texts(value, texts)
    elif isinstance(node, (list, tuple, set)):
        for value in node:
            config_texts(value, texts)
    elif isinstance(getattr(node, "value", None), str):
        # esphome.core.Lambda: its code
        texts.append(node.value)
    return texts


def used_entries(table, texts):
    """The entries of a table whose English text the firmware has somewhere: the others can never be looked up.
    A text inside another counts ("Plug" in "Plug 2", a name in a lambda), so nothing used is left out."""
    everything = "\n".join(texts)
    return [(english, translated) for english, translated in table if english in everything]


def c_string(text):
    """A C string literal; every non-ASCII byte as an octal escape (always three digits)."""
    out = []
    for byte in text.encode("utf-8"):
        char = chr(byte)
        if char in ('"', '\\'):
            out.append("\\" + char)
        elif 32 <= byte < 127:
            out.append(char)
        else:
            out.append("\\" + f"{byte:03o}")
    return '"' + "".join(out) + '"'


