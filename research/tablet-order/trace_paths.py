"""Minimal second implementation of the two word paths. Python standard library only.

Pass the original TSV, PI collection folder and published XHTML. No result files
are opened. Each of the two starts was selected in the larger experiment.
"""

from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "partial-inventory"))
from inventory import normalize, catalog  # noqa: E402

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = {c: (i % 9 + 1) * 10 ** (i // 9) for i, c in enumerate(ABC)}
VALUES.update({"ء": 1, "ة": 5, "ؤ": 6, "ئ": 10})
NAMES = {
    s: sum(VALUES[c] for c in s)
    for s in (ROOT / "order-clues/bridge-titles.txt").read_text().split()
}
TARGETS = {"509435927": "BH11278", "599730971": "BH00493"}


def texts(original, folder, edition):
    with (ROOT / "text-families/components.csv").open(encoding="utf8") as f:
        excluded = {r["pin"] for r in csv.DictReader(f) if r["pin"] != r["main"]}
    excluded.update(k for k, v in catalog(Path(folder)).items() if v["Extract"].strip())
    raw = Path(original).read_bytes()
    if (
        sha256(raw).hexdigest()
        != "a5a8c78698d513b0c87e9c62cb5a4c7f9c98c7e74b22174a22c8d02812fb60e8"
    ):
        raise ValueError("Unexpected original TSV")
    d = defaultdict(dict)
    for line in raw.decode().splitlines():
        k, p, s = line.split("\t")
        if k.startswith("BH") and k not in excluded:
            d[k][int(p)] = s
    if len(d) != 11117:
        raise ValueError("Unexpected eligible set")
    extra = {}
    for elem in ElementTree.parse(edition).iter():
        if elem.get("class") != "xc dd":
            continue
        key = next((a.get("id") for a in elem.iter() if a.get("class") == "sf"), None)
        if key in TARGETS:
            blocks = [
                normalize("".join(p.itertext()))
                for p in elem.iter()
                if p.tag.endswith("}p")
            ]
            extra[TARGETS[key]] = dict(enumerate(filter(None, blocks), 1))
    if len(extra) != 2:
        raise ValueError("Both official items are required")
    return dict(d), extra


def index(documents, split):
    left = defaultdict(list)
    right = defaultdict(list)
    for k, pages in documents.items():
        hits = []
        n = 0
        for p, s in pages.items():
            joined = re.sub(r"(?<!\S)و ", "و", s)
            if split:
                joined = re.sub(r"(?<!\S)(و?الذين)هم(?!\S)", r"\1 هم", joined)
            words = joined.split()
            for i, w in enumerate(words):
                name = w if w in NAMES else w.removeprefix("و")
                if name in NAMES:
                    hits.append((name, n, p, i + 1, words[i - 1] if i else None))
                n += 1
        for name, at, p, j, before in hits:
            loc = (p, j, before)
            right[name, at].append((k, loc))
            left[k].append((name, n - at, loc))
    return left, right


def follow(start, left, right):
    path = []
    stream = []
    k = start
    while k not in path:
        path.append(k)
        matches = defaultdict(list)
        for name, tail, here in left[k]:
            head = NAMES[name] - tail
            for dest, there in right.get((name, head), ()):
                if dest != k:
                    matches[dest].append((there, here, name, tail, head))
        scores = {dest: len({r[2] for r in rows}) for dest, rows in matches.items()}
        high = max(scores.values(), default=0)
        best = [d for d, n in scores.items() if n == high]
        if high < 2 or len(best) != 1:
            print(k, "stop,", high, "distinct names,", len(best), "leaders")
            break
        dest = best[0]
        if dest in path:
            break
        proof = sorted(matches[dest], key=lambda r: (r[0][:2], r[1][:2]))
        for there, here, name, tail, head in proof:
            print(
                k,
                here[:2],
                "→",
                dest,
                there[:2],
                name,
                tail,
                "+",
                head,
                "=",
                NAMES[name],
            )
        there, here = proof[0][:2]
        if not stream:
            stream.append(here[2])
        stream.append(there[2])
        k = dest
    print("Before", " ".join(w or "∅" for w in stream))
    return path, stream


if __name__ == "__main__":
    inventory, official = texts(*sys.argv[1:])
    for split, start in [(False, "BH07509"), (True, "BH06424")]:
        for change in (False, True):
            print("Split الذينهم", split, "Replace two works", change)
            path, stream = follow(
                start, *index(inventory | official if change else inventory, split)
            )
            expected = (
                "في المناد علي هذا الله المهيمن"
                if not split
                else "الافق القلم المهيمن هو الامر الله"
            )
            assert stream == expected.split()[: 3 if change and split else 6]
