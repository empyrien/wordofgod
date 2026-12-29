"""Repeat the third step with the Persian letters repaired, and report Arabic and Persian apart. Written after the result was known.

Usage: python3 after.py COLLECTION QURAN_JSON
Adds the places that were not drawn if reader-C.csv and reader-D.csv are there. Writes chance-repaired.json, after.csv and after.json.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import extract
import match

REPAIR = str.maketrans({"پ": "ب", "چ": "ج", "ژ": "ز", "گ": "ك"})
extract.text.FOLD = {**extract.text.FOLD, **REPAIR}
PERSIAN = {"از", "است", "را", "كه", "در", "به", "اكر", "نيست", "شود", "بر", "هر", "ان"}


def language(raw):
    words = re.findall("[ء-ي]+", extract.text.bare(raw))
    return "Persian" if re.search("[پچژگ]", raw) or sum(w in PERSIAN - {"ان"} for w in words) else "Arabic"


def main():
    folder = Path(sys.argv[1])
    sources = {"bab": match.Source((p, s[1]) for p, s in extract.bab_streams(folder).items()),
               "quran": match.Source([("Q", extract.quran_keys(sys.argv[2])[0])])}
    path = match.HERE / "chance-repaired.json"
    if not path.exists():
        path.write_text(json.dumps(match.chance(folder, sources), indent=1) + "\n")
    limits = json.loads(path.read_text())
    texts = {pin: extract.keyed(extract.stream(raw)[1]) for pin, _, raw in extract.inventory.records(folder, "BH")}
    baha = match.Source(texts.items())
    rows = list(csv.DictReader(open(match.HERE / "stretches.csv", encoding="utf-8")))
    if (match.HERE / "stretches-rest.csv").exists():
        rows += list(csv.DictReader(open(match.HERE / "stretches-rest.csv", encoding="utf-8")))
    out = []
    for r in rows:
        q = extract.keyed(extract.stream(r["text"].replace("¶", " ").encode())[1])
        score, pos = sources[r["kind"]].best(q)
        near = next((w for w in sources[r["kind"]].where[pos:pos + 120] if w), ("", 0))[0] if score else ""
        others = {k: v for k, v in baha.best(q, skip=r["pin"], many=True).items() if v[0] >= .8}
        out.append(dict(id=r["id"], kind=r["kind"], drawn="no" if r["id"].startswith("M") else "yes", pin=r["pin"], paragraph=r["paragraph"], words=len(q),
                        language=language(r["text"]), before=r["verdict"], score=round(score, 3),
                        verdict=match.verdict(score, limits[r["kind"]][match.size(max(6, len(q)))]), nearest=near,
                        other_texts=len(others), others=" ".join(sorted(others)[:12]), text=r["text"]))
    with open(match.HERE / "after.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    table = {}
    for drawn in ("yes", "no"):
        for k in ("bab", "quran"):
            for l in ("Arabic", "Persian"):
                c = Counter(r["verdict"] for r in out if (r["kind"], r["language"], r["drawn"]) == (k, l, drawn))
                if c:
                    table[f"{k}, {l}, {'drawn' if drawn == 'yes' else 'not drawn'}"] = dict(c)
    changed = [(r["id"], r["before"], r["verdict"]) for r in out if r["before"] != r["verdict"]]
    (match.HERE / "after.json").write_text(json.dumps(dict(table=table, changed=changed), indent=1) + "\n")
    print(json.dumps(table, indent=1), changed)


if __name__ == "__main__":
    main()
