"""Stage 2 of protocol.md: short matches cued by a title of the Báb.

Usage: python3 stage2.py COLLECTION QURAN_JSON [--write FOLDER]
Writes stage2-places.csv here and stage2-sheet.txt to FOLDER.
"""
import csv
import importlib.util
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("short_quotes_extract", HERE / "extract.py")
s1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s1)
text = s1.text
SEED = 20261215
TITLE = re.compile(r"^(و|ف|ب|ل|از|كه)?(ال)?(نقطه|نقطة|مبشر|مبشري|مبشرى)$")


def titled(baha, q):
    keys, at, pieces = baha[q["pin"]][1][q["paragraph"] - 1]
    before = pieces[max(0, at[q["start"]] - 40):at[q["start"]]]
    return any(TITLE.match(re.sub("[^ء-ي]", "", text.bare(w))) for w in before)


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, _, _ = text.quran(qpath)
    qset = set(s1.grams([text.key(t) for t in qt], s1.RUN))
    bab, baha = s1.load(folder, "BB"), s1.load(folder, "BH")
    index = defaultdict(list)
    for pin, (_, paras) in bab.items():
        for n, (keys, _, _) in enumerate(paras, 1):
            for i, g in enumerate(s1.grams(keys, s1.RUN)):
                index[g].append((pin, n, i))
    index = {g: p for g, p in index.items() if g not in qset and len({x[0] for x in p}) <= s1.MAX_SOURCES}
    used = defaultdict(set)
    for pin, (_, paras) in baha.items():
        for keys, _, _ in paras:
            for g in s1.grams(keys, s1.RUN):
                if g in index:
                    used[g].add(pin)
    formula = {g for g, p in used.items() if len(p) > s1.MAX_BH}
    earlier = set()
    with open(HERE.parent / "bab-quoted" / "places.csv", encoding="utf-8") as f:
        earlier |= {(r["pin"], int(r["paragraph"])) for r in csv.DictReader(f)}
    with open(HERE / "places.csv", encoding="utf-8") as f:
        stage1 = {(r["pin"], int(r["paragraph"]), int(r["start"])) for r in csv.DictReader(f)}
    found = []
    for pin, (row, paras) in baha.items():
        total = sum(len(k) for k, _, _ in paras)
        mine = []
        for n, (keys, _, _) in enumerate(paras, 1):
            hits = [i for i, g in enumerate(s1.grams(keys, s1.RUN)) if g in index and g not in formula]
            for a, b in s1.spans(hits, s1.RUN, len(keys), s1.JOIN):
                src, where = Counter(), {}
                for i in hits:
                    if a <= i < b:
                        for p, m, j in index[tuple(keys[i:i + s1.RUN])]:
                            src[p] += 1
                            where.setdefault(p, (m, j))
                best = max(src, key=lambda p: (src[p], p))
                mine.append(dict(pin=pin, paragraph=n, start=a, end=b, length=b - a, source=best,
                                 source_paragraph=where[best][0], source_start=where[best][1], sources=len(src)))
        if sum(m["length"] for m in mine) / max(total, 1) > .5:
            continue
        found += [m for m in mine if s1.SHORT[0] <= m["length"] <= s1.SHORT[1] and (m["pin"], m["paragraph"]) not in earlier
                  and (m["pin"], m["paragraph"], m["start"]) not in stage1]
    cue = [m for m in found if titled(baha, m)]
    groups = defaultdict(list)
    for m in cue:
        groups[m["source"], m["source_paragraph"]].append(m)
    rng = random.Random(SEED)
    chosen = [rng.choice(sorted(g, key=lambda q: (q["pin"], q["paragraph"], q["start"]))) for _, g in sorted(groups.items())]
    if len(chosen) > s1.CAP:
        chosen = rng.sample(chosen, s1.CAP)
    for m in chosen:
        keys = baha[m["pin"]][1][m["paragraph"] - 1][0]
        m["marked"] = int(s1.marked(keys[m["start"]:m["end"]]))
    print("short and new", len(found), "title-cued", len(cue), "Báb paragraphs", len(groups), "sample", len(chosen),
          "marked", sum(m["marked"] for m in chosen), "texts", len({m["pin"] for m in chosen}))
    if "--write" in sys.argv:
        rng.shuffle(chosen)
        for i, m in enumerate(chosen, 1):
            m["place_id"] = f"R{i:03}"
        fields = ["place_id", "pin", "paragraph", "start", "end", "length", "marked", "source", "source_paragraph",
                  "source_start", "sources"]
        with open(HERE / "stage2-places.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(chosen)
        out = Path(sys.argv[sys.argv.index("--write") + 1])
        with open(out / "stage2-sheet.txt", "w", encoding="utf-8") as f:
            for m in chosen:
                f.write(f"{m['place_id']}\n{s1.show(baha[m['pin']][1], m['paragraph'], m['start'], m['end'], 60, 90)}\n\n")


if __name__ == "__main__":
    main()
