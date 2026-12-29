"""Find short quotations of the Báb (5 to 9 words) in Bahá'u'lláh's texts, after protocol.md.

Usage: python3 extract.py COLLECTION QURAN_JSON [--write FOLDER]
Without --write it prints counts only. With it, it writes places.csv here and the reading sheet to FOLDER.
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
sys.path.insert(0, str(HERE.parent / "changed-word-reading"))
import importlib.util
import text

_spec = importlib.util.spec_from_file_location("bab_quoted_extract", HERE.parent / "bab-quoted" / "extract.py")
_earlier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_earlier)
load, grams, spans, cued, show = _earlier.load, _earlier.grams, _earlier.spans, _earlier.cued, _earlier.show

RUN = 5
JOIN = 3
SHORT = (5, 9)
MAX_SOURCES = 4
MAX_BH = 12
CAP = 150
SEED = 20261214
LETTER_NAMES = {"الف", "باء", "تاء", "ثاء", "جيم", "حاء", "خاء", "دال", "ذال", "راء", "زاء", "زاي", "سين", "شين", "صاد",
                "ضاد", "طاء", "ظاء", "عين", "غين", "فاء", "قاف", "كاف", "لام", "ميم", "نون", "هاء", "واو", "ياء", "همزه"}
COUNTING = {"حرف", "حروف", "احرف", "عدد", "اعداد", "حساب", "عده"}
NUMBER_WORDS = {"واحد", "واحده", "احد", "اثنين", "اثنان", "اثني", "ثلاث", "ثلاثه", "اربع", "اربعه", "خمس", "خمسه", "ست", "سته",
                "سبع", "سبعه", "ثمان", "ثمانيه", "تسع", "تسعه", "عشر", "عشره", "عشرين", "ثلاثين", "اربعين", "خمسين", "ستين",
                "سبعين", "ثمانين", "تسعين", "مائه", "ميه", "الف", "الاف", "الوف", "مئات", "يك", "دو", "سه", "چهار", "پنج", "شش",
                "هفت", "هشت", "نه", "ده", "صد", "هزار", "نوزده", "تسعه عشر"}


def marked(words):
    for w in words:
        b = re.sub(r"^(و|ف|ب|ل|ك)?(ال)?", "", w)
        if re.search(r"[0-9٠-٩۰-۹]", w):
            return True
        if w in LETTER_NAMES or b in LETTER_NAMES or w in COUNTING or b in COUNTING or w in NUMBER_WORDS or b in NUMBER_WORDS:
            return True
    return False


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, _, _ = text.quran(qpath)
    qset = set(grams([text.key(t) for t in qt], RUN))
    bab, baha = load(folder, "BB"), load(folder, "BH")
    index = defaultdict(list)
    for pin, (_, paras) in bab.items():
        for n, (keys, _, _) in enumerate(paras, 1):
            for i, g in enumerate(grams(keys, RUN)):
                index[g].append((pin, n, i))
    index = {g: p for g, p in index.items() if g not in qset and len({x[0] for x in p}) <= MAX_SOURCES}
    used = defaultdict(set)
    for pin, (_, paras) in baha.items():
        for keys, _, _ in paras:
            for g in grams(keys, RUN):
                if g in index:
                    used[g].add(pin)
    formula = {g for g, p in used.items() if len(p) > MAX_BH}
    earlier = set()
    with open(HERE.parent / "bab-quoted" / "places.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            earlier.add((r["pin"], int(r["paragraph"])))
    found, long_ = [], 0
    for pin, (row, paras) in baha.items():
        total = sum(len(k) for k, _, _ in paras)
        mine = []
        for n, (keys, _, _) in enumerate(paras, 1):
            hits = [i for i, g in enumerate(grams(keys, RUN)) if g in index and g not in formula]
            for a, b in spans(hits, RUN, len(keys), JOIN):
                src = Counter()
                where = {}
                for i in hits:
                    if a <= i < b:
                        for p, m, j in index[tuple(keys[i:i + RUN])]:
                            src[p] += 1
                            where.setdefault(p, (m, j))
                best = max(src, key=lambda p: (src[p], p))
                mine.append(dict(pin=pin, paragraph=n, start=a, end=b, length=b - a, source=best,
                                 source_paragraph=where[best][0], source_start=where[best][1], sources=len(src),
                                 title=row.get("Title", "")))
        if sum(m["length"] for m in mine) / max(total, 1) > .5:
            continue
        for m in mine:
            if not SHORT[0] <= m["length"] <= SHORT[1]:
                long_ += 1
            elif (m["pin"], m["paragraph"]) not in earlier:
                found.append(m)
    cue = [m for m in found if cued(baha, m)]
    groups = defaultdict(list)
    for m in cue:
        groups[m["source"], m["source_paragraph"]].append(m)
    rng = random.Random(SEED)
    chosen = [rng.choice(sorted(g, key=lambda q: (q["pin"], q["paragraph"], q["start"]))) for _, g in sorted(groups.items())]
    if len(chosen) > CAP:
        chosen = rng.sample(chosen, CAP)
    for m in chosen:
        keys = baha[m["pin"]][1][m["paragraph"] - 1][0]
        m["marked"] = int(marked(keys[m["start"]:m["end"]]))
    print("matches", len(found) + long_, "long", long_, "short and new", len(found), "cued", len(cue),
          "Báb paragraphs", len(groups), "sample", len(chosen), "marked", sum(m["marked"] for m in chosen))
    print("sources", Counter(m["source"] for m in chosen).most_common(8))
    print("texts", len({m["pin"] for m in chosen}), Counter(m["pin"] for m in chosen).most_common(6))
    if "--write" in sys.argv:
        rng.shuffle(chosen)
        for i, m in enumerate(chosen, 1):
            m["place_id"] = f"P{i:03}"
        fields = ["place_id", "pin", "paragraph", "start", "end", "length", "marked", "source", "source_paragraph",
                  "source_start", "sources"]
        with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(chosen)
        out = Path(sys.argv[sys.argv.index("--write") + 1])
        with open(out / "sheet.txt", "w", encoding="utf-8") as f:
            for m in chosen:
                f.write(f"{m['place_id']}\n{show(baha[m['pin']][1], m['paragraph'], m['start'], m['end'], 60, 90)}\n\n")
        with open(out / "sources.txt", "w", encoding="utf-8") as f:
            for m in chosen:
                paras = bab[m["source"]][1]
                end = min(m["source_start"] + m["length"], len(paras[m["source_paragraph"] - 1][0]))
                f.write(f"{m['place_id']} {m['source']} ¶{m['source_paragraph']}\n"
                        f"{show(paras, m['source_paragraph'], m['source_start'], end, 40, 40)}\n\n")


if __name__ == "__main__":
    main()
