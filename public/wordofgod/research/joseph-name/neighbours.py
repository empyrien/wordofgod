"""The comparison described in addendum.md. Usage: python3 neighbours.py COLLECTION"""
import json
import re
import sys
from math import comb
from pathlib import Path

import score
from extract import FORMS, HERE, PREFIX, inventory, letters, text
from names import HUSAYN

REACH, CLOSE = 300, 15
KARBALA = {text.bare(w).replace("ء", "") for w in "الطف كربلا شمر الشمر يزيد سنان السنان خولي فرات الفرات ظمآن عطش مصرع الشهداء".split()}
MARTYRS = {"BH00117", "BH00416", "BH00641", "BH01958", "BH08796", "BH08966", "BH11928"}
OTHERS = {n: re.compile(PREFIX + w) for n, w in (("Nimrod", "نمرود"), ("Pharaoh", "فرعون"))}


def imam(words):
    out = []
    for i, w in enumerate(words):
        if HUSAYN.fullmatch(w) and ("الحسين" in w or any(x in KARBALA for x in words[max(0, i - CLOSE):i + CLOSE + 1])):
            out.append(i)
    return out


def fisher(a, n, b, m):
    """Chance of a or more hits in the first group with the margins fixed."""
    k = a + b
    return sum(comb(n, x) * comb(m, k - x) for x in range(a, min(n, k) + 1)) / comb(n + m, k)


def main():
    want = {}
    for p in score.load().values():
        if p["author"] == "BH" and p["name"] == "joseph" and p["a"]["who"] == p["b"]["who"] == "F" and p["known"] == "0":
            want.setdefault(p["pin"], set()).add(int(p["paragraph"]))
    sides, hits = {"Joseph": [], "comparison": []}, {"Joseph": [], "comparison": []}
    sizes = {"Joseph": [], "comparison": []}
    for pin, _, raw in inventory.records(Path(sys.argv[1]), "BH"):
        if pin == "BH00367" or pin in MARTYRS:
            continue
        pieces = [(n, w) for n, para in enumerate(inventory.paragraphs(raw), 1) for w in para.split()]
        words = [letters(w) for _, w in pieces]
        if pin in want:
            side = "Joseph"
            at = [i for i, w in enumerate(words) if pieces[i][0] in want[pin] and FORMS["joseph"].fullmatch(w)]
        else:
            side = "comparison"
            at = [i for i, w in enumerate(words) if any(r.fullmatch(w) for r in OTHERS.values())]
            if " ارض الصاد " in " ".join(words):
                continue
        if not at:
            continue
        sides[side].append(pin)
        sizes[side].append(len(words))
        if any(abs(i - j) <= REACH for i in at for j in imam(words)):
            hits[side].append(pin)
    a, n, b, m = len(hits["Joseph"]), len(sides["Joseph"]), len(hits["comparison"]), len(sides["comparison"])
    out = dict(joseph=dict(hits=a, texts=n, pins=hits["Joseph"], median_words=sorted(sizes["Joseph"])[n // 2]),
               comparison=dict(hits=b, texts=m, pins=hits["comparison"], median_words=sorted(sizes["comparison"])[m // 2]),
               p=round(fisher(a, n, b, m), 4))
    (HERE / "neighbours.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
