"""Find where Bahá'u'lláh's texts repeat the Báb's word for word, and Qur'an quotations in the same texts for comparison.

Usage: python3 extract.py COLLECTION QURAN_JSON [--write]
Without --write it prints counts only. --write FOLDER also writes places.csv here and the reading sheets to FOLDER.
"""
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
sys.path.insert(0, str(HERE.parent / "changed-word-reading"))
import inventory
import text

RUN = 8            # words in a row shared with the Báb
QRUN = 5           # words in a row shared with the Qur'an
MAX_SOURCES = 4    # a phrase in more of the Báb's texts than this is a formula
MAX_BH = 12        # a phrase in more of Bahá'u'lláh's texts than this is a formula
JOIN = 25          # runs this close in one paragraph are one quotation
MATCHED = 10       # words shared with the Báb that a place in the sample must have
SEED = 20261214
CUE = re.compile(r"^(و|ف)?(قال|قوله|قولي|يقول|تقول|قل|ميفرمايد|ميفرمايند|فرموده|فرمودهاند|فرمودند|فرمايد|نزل|نازل|انزل|"
                 r"كتب|ذكر|مرقوم|بيان|نقطه|نقطة|النقطه|مبشر|مبشري|اعلي|الاعلي)$")


def load(folder, prefix):
    out = {}
    for pin, row, raw in inventory.records(folder, prefix):
        paras = []
        for para in inventory.paragraphs(raw):
            keys, at, pieces = [], [], para.split()
            for j, piece in enumerate(pieces):
                for r, _ in text.words(piece):
                    keys.append(text.key(r))
                    at.append(j)
            paras.append((keys, at, pieces))
        out[pin] = (row, paras)
    return out


def grams(keys, n):
    return [tuple(keys[i:i + n]) for i in range(len(keys) - n + 1)]


def spans(hits, n, length, join):
    """Join gram positions into word spans."""
    out = []
    for i in hits:
        if out and i <= out[-1][1] + join:
            out[-1][1] = max(out[-1][1], i + n)
        else:
            out.append([i, i + n])
    return out


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, qrefs, _ = text.quran(qpath)
    qk = [text.key(t) for t in qt]
    q5 = defaultdict(list)
    for i, g in enumerate(grams(qk, QRUN)):
        q5[g].append(i)
    q8 = set(grams(qk, RUN))
    bab, baha = load(folder, "BB"), load(folder, "BH")
    index = defaultdict(list)
    for pin, (_, paras) in bab.items():
        for n, (keys, _, _) in enumerate(paras, 1):
            for i, g in enumerate(grams(keys, RUN)):
                index[g].append((pin, n, i))
    index = {g: p for g, p in index.items() if g not in q8 and len({x[0] for x in p}) <= MAX_SOURCES}
    used = defaultdict(set)
    for pin, (_, paras) in baha.items():
        for keys, _, _ in paras:
            for g in grams(keys, RUN):
                if g in index:
                    used[g].add(pin)
    formula = {g for g, p in used.items() if len(p) > MAX_BH}
    quotes, qquotes = [], []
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
                mine.append(dict(pin=pin, paragraph=n, start=a, end=b, matched=sum(1 for i in hits if a <= i < b) + RUN - 1,
                                 source=best, source_paragraph=where[best][0], source_start=where[best][1], sources=len(src)))
        # a text that is mostly the Báb's own words is a copy and no quotation
        share = sum(m["end"] - m["start"] for m in mine) / max(total, 1)
        if share > .5:
            continue
        quotes += mine
        if mine:
            for n, (keys, _, _) in enumerate(paras, 1):
                hits = [i for i, g in enumerate(grams(keys, QRUN)) if g in q5 and len(q5[g]) <= 3]
                taken = [(m["start"], m["end"]) for m in mine if m["paragraph"] == n]
                for a, b in spans(hits, QRUN, len(keys), 8):
                    if any(a < d and c < b for c, d in taken):
                        continue
                    i = q5[tuple(keys[a:a + QRUN])][0]
                    qquotes.append(dict(pin=pin, paragraph=n, start=a, end=b, sura=qrefs[i][0], verse=qrefs[i][1]))
    print("Báb texts", len(bab), "Bahá'u'lláh texts", len(baha))
    print("quotations of the Báb", len(quotes), "in", len({q["pin"] for q in quotes}), "texts, from", len({q["source"] for q in quotes}), "works")
    print("by length", Counter(min(60, (q["end"] - q["start"]) // 10 * 10) for q in quotes))
    print("top texts", Counter(q["pin"] for q in quotes).most_common(12))
    print("top works", Counter(q["source"] for q in quotes).most_common(12))
    print("Qur'an quotations in the same texts", len(qquotes), "in", len({q["pin"] for q in qquotes}))
    if "--write" in sys.argv:
        write(bab, baha, quotes, qquotes)



def cued(baha, q):
    keys, at, pieces = baha[q["pin"]][1][q["paragraph"] - 1]
    before = pieces[max(0, at[q["start"]] - 40):at[q["start"]]]
    return any(CUE.match(re.sub("[^ء-ي]", "", text.bare(w))) for w in before)


def show(paras, number, start, end, before, after):
    """The passage with its context, running over paragraph borders. A long passage is shortened in the middle."""
    keys, at, pieces = paras[number - 1]
    a, b = at[start], at[min(end, len(at)) - 1] + 1
    left = [w for _, _, p in paras[max(0, number - 4):number - 1] for w in p + ["¶"]] + pieces[:a]
    right = pieces[b:] + [w for _, _, p in paras[number:number + 4] for w in ["¶"] + p]
    body = pieces[a:b]
    if len(body) > 70:
        body = body[:40] + ["[…]"] + body[-25:]
    return f"{' '.join(left[-before:])} ⟦{' '.join(body)}⟧ {' '.join(right[:after])}"


def write(bab, baha, quotes, qquotes):
    rng = random.Random(SEED)
    groups = defaultdict(list)
    for q in quotes:
        if q["matched"] >= MATCHED and cued(baha, q):
            groups[q["source"], q["source_paragraph"]].append(q)
    chosen = [rng.choice(sorted(g, key=lambda q: (q["pin"], q["paragraph"], q["start"]))) for _, g in sorted(groups.items())]
    need = Counter(q["pin"] for q in chosen)
    controls = []
    for pin in sorted(need):
        pool = [q for q in qquotes if q["pin"] == pin and cued(baha, q)]
        seen, distinct = set(), []
        rng.shuffle(pool)
        for q in pool:
            if (q["sura"], q["verse"]) not in seen:
                seen.add((q["sura"], q["verse"]))
                distinct.append(q)
        controls += distinct[:need[pin]]
    if len(controls) > 90:
        controls = rng.sample(controls, 90)
    places = [dict(kind="bab", **q) for q in chosen] + [dict(kind="quran", **q) for q in controls]
    rng.shuffle(places)
    for i, p in enumerate(places, 1):
        p["use_id"] = f"U{i:03}"
    order = [p for p in places if p["kind"] == "bab"]
    rng.shuffle(order)
    for i, p in enumerate(order, 1):
        p["source_id"] = f"S{i:03}"
    fields = ["use_id", "kind", "source_id", "pin", "paragraph", "start", "end", "matched", "source", "source_paragraph",
              "source_start", "sources", "sura", "verse"]
    with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, restval="")
        w.writeheader()
        w.writerows(places)
    out = Path(sys.argv[sys.argv.index("--write") + 1])
    with open(out / "uses.txt", "w", encoding="utf-8") as f:
        for p in places:
            f.write(f"{p['use_id']}\n{show(baha[p['pin']][1], p['paragraph'], p['start'], p['end'], 40, 90)}\n\n")
    with open(out / "sources.txt", "w", encoding="utf-8") as f:
        for p in order:
            paras = bab[p["source"]][1]
            end = min(p["source_start"] + p["end"] - p["start"], len(paras[p["source_paragraph"] - 1][0]))
            f.write(f"{p['source_id']}\n{show(paras, p['source_paragraph'], p['source_start'], end, 60, 50)}\n\n")
    print("sample", Counter(p["kind"] for p in places), "texts", len(need), Counter(q["pin"] for q in chosen).most_common(6))


if __name__ == "__main__":
    main()
