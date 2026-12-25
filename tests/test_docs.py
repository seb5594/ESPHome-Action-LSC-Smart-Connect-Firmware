"""The links between the pages of the documentation: every file and every heading they point at has to exist."""

import re
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import devices  # noqa: E402

CODE_BLOCK = re.compile(r"^```.*?^```", re.S | re.M)
INLINE_CODE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r"\]\(((?:[^()\s]|\([^()\s]*\))+)\)")  # one level of brackets inside, as in "Strip (10 m).yaml"

# The heads of the Collection pages are parts of a page that lives in another repository.
SKIPPED = ("docs/collection/",)


def pages():
    for path in sorted(ROOT.rglob("*.md")):
        name = path.relative_to(ROOT).as_posix()
        if not name.startswith((".", *SKIPPED)):
            yield path


def anchors(path):
    text = CODE_BLOCK.sub("", path.read_text(encoding="utf-8"))
    titles = re.findall(r"^#+ +(.+?)\s*$", text, re.M)
    return {devices.anchor(re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", title).replace("`", "")) for title in titles}


class LinkTest(unittest.TestCase):
    def test_links_point_at_something(self):
        for page in pages():
            text = INLINE_CODE.sub("", CODE_BLOCK.sub("", page.read_text(encoding="utf-8")))
            for link in LINK.findall(text):
                if re.match(r"[a-z]+:", link):
                    continue
                with self.subTest(page=page.relative_to(ROOT).as_posix(), link=link):
                    file, _, anchor = unquote(link).partition("#")
                    target = (page.parent / file).resolve() if file else page
                    self.assertTrue(target.exists(), "no such file")
                    if anchor and target.suffix == ".md":
                        self.assertIn(anchor, anchors(target), "no such heading")


if __name__ == "__main__":
    unittest.main()
