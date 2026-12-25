#!/usr/bin/env python3
"""When were the Action products online? The first and the last capture of their product page in the Internet Archive.

    python availability.py                 all articles of docs/devices.json, writes docs/availability.json
    python availability.py 3207853 ...     only these articles
    python availability.py --import F      take the result of an earlier run (a JSON file {article: {first, last}})

A capture of action.com/<country>/p/<article>/ with status 200 means that the page existed that day. The first
one is a LATE bound for the market launch (Action lists a product some time after it is in the stores, and the
Archive finds it some time after that), the last one an EARLY bound for the end of the sale (a page that is
still online is captured again and again, so a last capture of a month ago says "still there"). Both are
evidence, not dates: docs/catalog.yaml keeps the dates `since` and `until` a person has settled on.
"""

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "docs" / "availability.json"


def captures(article, limit):
    url = ("https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(f"action.com/*/p/{article}/*", safe="*/") +
           f"&fl=timestamp&filter=statuscode:200&limit={limit}&output=txt")
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return [line.strip() for line in response.read().decode().splitlines() if line.strip()]
        except OSError:
            time.sleep(3)
    return None


def month(stamp):
    """20240229055620 -> 2024-02"""
    if not stamp:
        return None
    return stamp[:4] + "-" + stamp[4:6] if len(stamp) >= 6 and stamp[:6].isdigit() else stamp


def save(result):
    OUT.write_text(json.dumps(dict(sorted(result.items())), indent=1) + "\n", encoding="utf-8")


def main():
    result = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if len(sys.argv) == 3 and sys.argv[1] == "--import":
        for article, entry in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")).items():
            result[article] = {"first": month(entry.get("first")), "last": month(entry.get("last"))}
        save(result)
        print(len(result), "articles")
        return
    devices = json.loads((ROOT / "docs" / "devices.json").read_text(encoding="utf-8"))
    ids = [d["article"] for d in devices["devices"]] + [d["id"] for d in devices["undocumented"]]
    articles = sys.argv[1:] or sorted({m.group(0) for i in ids for m in [re.match(r"\d{6,7}", str(i))] if m})
    for article in articles:
        first, last = captures(article, 1), captures(article, -1)
        if first is None or last is None:
            print(article, "no answer from the Archive", flush=True)
            continue
        result[article] = {"first": month(first[0] if first else None), "last": month(last[-1] if last else None)}
        print(article, result[article], flush=True)
        save(result)


if __name__ == "__main__":
    main()
