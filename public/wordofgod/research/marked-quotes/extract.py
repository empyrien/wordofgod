"""Find places where Bahá'u'lláh's texts share five or more words in a row with the Báb's, and the shared words
name a letter, a number or a count. After protocol.md.

Usage: python3 extract.py COLLECTION QURAN_JSON [--write FOLDER]
Without --write it prints counts only. With it, it writes places.csv here and the reading sheet to FOLDER.
"""
import csv
import importlib.util
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("short_quotes_extract", HERE.parent / "short-quotes" / "extract.py")
sq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sq)
text = sq.text
RUN, JOIN, MAX_SOURCES, MAX_BH = sq.RUN, sq.JOIN, sq.MAX_SOURCES, sq.MAX_BH
MAX_LEN = 40          # longer matches are left out: a number word in a long passage is incidental
CAP = 120
SEED = 20261215
# Words that are ordinary words more often than numbers in Persian or Arabic, left out of the marker.
AMBIGUOUS = {"نه", "ده", "احد", "ست", "الف", "دو", "سه", "يك"}
NUMBERS = sq.NUMBER_WORDS - AMBIGUOUS
LETTERS = sq.LETTER_NAMES - {"الف", "عين"}


def marker(words):
    """The first word that names a letter, a number or a count, or None."""
    for w in words:
        b = re.sub(r"^(و|ف|ب|ل|ك)?(ال)?", "", w)
        if re.search(r"[0-9٠-٩۰-۹]", w):
            return w
        for x in (w, b):
            if x in LETTERS or x in sq.COUNTING or x in NUMBERS:
                return w
    return None


def matches(bab, baha, qset):
    index = defaultdict(list)
    for pin, (_, paras) in bab.items():
        for n, (keys, _, _) in enumerate(paras, 1):
            for i, g in enumerate(sq.grams(keys, RUN)):
                index[g].append((pin, n, i))
    index = {g: p for g, p in index.items() if g not in qset and len({x[0] for x in p}) <= MAX_SOURCES}
    used = defaultdict(set)
    for pin, (_, paras) in baha.items():
        for keys, _, _ in paras:
            for g in sq.grams(keys, RUN):
                if g in index:
                    used[g].add(pin)
    formula = {g for g, p in used.items() if len(p) > MAX_BH}
    found = []
    for pin, (row, paras) in baha.items():
        total = sum(len(k) for k, _, _ in paras)
        mine = []
        for n, (keys, _, _) in enumerate(paras, 1):
            hits = [i for i, g in enumerate(sq.grams(keys, RUN)) if g in index and g not in formula]
            for a, b in sq.spans(hits, RUN, len(keys), JOIN):
                src, where = Counter(), {}
                for i in hits:
                    if a <= i < b:
                        for p, m, j in index[tuple(keys[i:i + RUN])]:
                            src[p] += 1
                            where.setdefault(p, (m, j))
                best = max(src, key=lambda p: (src[p], p))
                mine.append(dict(pin=pin, paragraph=n, start=a, end=b, length=b - a, source=best,
                                 source_paragraph=where[best][0], source_start=where[best][1], sources=len(src)))
        if sum(m["length"] for m in mine) / max(total, 1) > .5:
            continue
        found += mine
    return found


def earlier_places():
    seen = set()
    for f in [HERE.parent / "bab-quoted" / "places.csv", HERE.parent / "short-quotes" / "places.csv",
              HERE.parent / "short-quotes" / "stage2-places.csv"]:
        with open(f, encoding="utf-8") as h:
            seen |= {(r["pin"], int(r["paragraph"])) for r in csv.DictReader(h)}
    return seen


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, _, _ = text.quran(qpath)
    qset = set(sq.grams([text.key(t) for t in qt], RUN))
    bab, baha = sq.load(folder, "BB"), sq.load(folder, "BH")
    found = matches(bab, baha, qset)
    earlier = earlier_places()
    fresh = [m for m in found if m["length"] <= MAX_LEN and (m["pin"], m["paragraph"]) not in earlier]
    for m in fresh:
        keys = baha[m["pin"]][1][m["paragraph"] - 1][0]
        m["marker"] = marker(keys[m["start"]:m["end"]]) or ""
    marked = [m for m in fresh if m["marker"]]
    groups = defaultdict(list)
    for m in marked:
        groups[m["source"], m["source_paragraph"]].append(m)
    rng = random.Random(SEED)
    chosen = [rng.choice(sorted(g, key=lambda q: (q["pin"], q["paragraph"], q["start"]))) for _, g in sorted(groups.items())]
    if len(chosen) > CAP:
        chosen = rng.sample(chosen, CAP)
    print("matches", len(found), "fresh up to", MAX_LEN, "words", len(fresh), "marked", len(marked),
          "Báb paragraphs", len(groups), "sample", len(chosen), "texts", len({m["pin"] for m in chosen}))
    print("cued", sum(bool(sq.cued(baha, m)) for m in chosen))
    print("markers", Counter(re.sub(r"^(و|ف|ب|ل|ك)?(ال)?", "", m["marker"]) for m in chosen).most_common(20))
    if "--write" in sys.argv:
        rng.shuffle(chosen)
        for i, m in enumerate(chosen, 1):
            m["place_id"] = f"M{i:03}"
            m["cued"] = int(bool(sq.cued(baha, m)))
        fields = ["place_id", "pin", "paragraph", "start", "end", "length", "marker", "cued", "source",
                  "source_paragraph", "source_start", "sources"]
        with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(chosen)
        out = Path(sys.argv[sys.argv.index("--write") + 1])
        with open(out / "sheet.txt", "w", encoding="utf-8") as f:
            for m in chosen:
                f.write(f"{m['place_id']}\n{sq.show(baha[m['pin']][1], m['paragraph'], m['start'], m['end'], 60, 90)}\n\n")


if __name__ == "__main__":
    main()
