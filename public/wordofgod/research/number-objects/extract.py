"""Whose words does Bahá'u'lláh count by number? Frame, test 1 and reading sheets, after protocol.md.

Usage: python3 extract.py COLLECTION QURAN_JSON [--write FOLDER]
Prints the frame size and test 1. With --write it writes test1.json and places.csv here
and four reading sheets, sheet-1.txt to sheet-4.txt, to FOLDER.
"""
import csv
import importlib.util
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("letter_objects_extract", HERE.parent / "letter-objects" / "extract.py")
lo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lo)
sq, mq, text = lo.sq, lo.mq, lo.text
SEED = 20261217
BEFORE, AFTER = 12, 25
SHEETS = 4
DRAWS = 100_000
CONTEXT = lo.CONTEXT


def stem(k):
    for p in ("وب", "فب", "ول", "فل", "ب", "ل", "ك"):
        if k.startswith(p) and k[len(p):].startswith(("عدد", "العدد")):
            k = k[len(p):]
            break
    if k.startswith("ال"):
        k = k[2:]
    return k


def cue(keys, i):
    k = keys[i]
    if stem(k).startswith("عدد") or "ابجد" in k:
        return True
    return k in ("حساب", "بحساب") and i + 1 < len(keys) and keys[i + 1] in ("الجمل", "جمل")


def frame(baha):
    """Merged windows of pieces around each cue, as (text, paragraph, first, last, cues)."""
    old = defaultdict(list)
    for r in lo.frame():
        a = int(r["word"])
        old[r["text"], int(r["paragraph"])].append((a, a + len(r["passage"].split()) - 1))
    out, dropped, cues = [], 0, 0
    for pin in sorted(baha):
        for p, (keys, at, pieces) in enumerate(baha[pin][1], 1):
            wins = []
            for i in range(len(keys)):
                if cue(keys, i):
                    cues += 1
                    a, b = max(0, at[i] - BEFORE), min(len(pieces) - 1, at[i] + AFTER)
                    if wins and a <= wins[-1][1]:
                        wins[-1][1] = max(wins[-1][1], b)
                        wins[-1][2] += 1
                    else:
                        wins.append([a, b, 1])
            for a, b, n in wins:
                if lo.touches(old[pin, p], a, b):
                    dropped += 1
                    continue
                out.append(dict(text=pin, paragraph=p, a=a, b=b, cues=n))
    return out, dropped, cues


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, _, _ = text.quran(qpath)
    qset = set(sq.grams([text.key(t) for t in qt], mq.RUN))
    bab, baha = sq.load(folder, "BB"), sq.load(folder, "BH")
    rows, dropped, cues = frame(baha)
    found = mq.matches(bab, baha, qset)
    cov = lo.covered(baha, found)
    windows = defaultdict(list)
    for r in rows:
        windows[r["text"], r["paragraph"]].append((r["a"], r["b"]))
    score, shares, nowin = 0, [], 0
    for r in rows:
        r["touch"] = int(lo.touches(cov[r["text"], r["paragraph"]], r["a"], r["b"]))
        n = r["b"] - r["a"] + 1
        hit = total = 0
        for p, (_, _, pieces) in enumerate(baha[r["text"]][1], 1):
            own = windows.get((r["text"], p), [])
            for s in range(0, len(pieces) - n + 1):
                if lo.touches(own, s, s + n - 1):
                    continue
                total += 1
                hit += lo.touches(cov[r["text"], p], s, s + n - 1)
        if total == 0:
            nowin += 1
            r["share"] = ""
            continue
        r["share"] = hit / total
        score += r["touch"]
        shares.append(r["share"])
    rng = random.Random(SEED)
    sims = [sum(rng.random() < s for s in shares) for _ in range(DRAWS)]
    more = (sum(x >= score for x in sims) + 1) / (DRAWS + 1)
    fewer = (sum(x <= score for x in sims) + 1) / (DRAWS + 1)
    result = dict(cues=cues, passages=len(rows), texts=len({r["text"] for r in rows}),
                  left_out_letter_frame=dropped, tested=len(shares), no_window=nowin, touching=score,
                  touching_all=sum(r["touch"] for r in rows), expected=round(sum(shares), 2),
                  p_more=round(more, 5), p_fewer=round(fewer, 5), matches=len(found), draws=DRAWS)
    print(json.dumps(result, ensure_ascii=False))
    if "--write" not in sys.argv:
        return
    (HERE / "test1.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    random.Random(SEED).shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["place_id"] = f"N{i:03}"
    bounds = [round(len(rows) * k / SHEETS) for k in range(SHEETS + 1)]
    out = Path(sys.argv[sys.argv.index("--write") + 1])
    with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["place_id", "text", "paragraph", "first", "last", "cues", "touch", "share", "sheet"])
        for s in range(SHEETS):
            for r in rows[bounds[s]:bounds[s + 1]]:
                share = "" if r["share"] == "" else round(r["share"], 4)
                w.writerow([r["place_id"], r["text"], r["paragraph"], r["a"], r["b"], r["cues"], r["touch"], share, s + 1])
    for s in range(SHEETS):
        part = rows[bounds[s]:bounds[s + 1]]
        with open(out / f"sheet-{s + 1}.txt", "w", encoding="utf-8") as f:
            for r in part:
                paras = baha[r["text"]][1]
                p = r["paragraph"]
                pieces = paras[p - 1][2]
                left = [w for _, _, q in paras[max(0, p - 3):p - 1] for w in q + ["¶"]] + pieces[:r["a"]]
                right = pieces[r["b"] + 1:] + [w for _, _, q in paras[p:p + 3] for w in ["¶"] + q]
                body = " ".join(pieces[r["a"]:r["b"] + 1])
                f.write(f"{r['place_id']}\n{' '.join(left[-CONTEXT:])} ⟦{body}⟧ {' '.join(right[:CONTEXT])}\n\n")
        print(f"sheet-{s + 1}: {part[0]['place_id']}-{part[-1]['place_id']}, {len(part)} items")


if __name__ == "__main__":
    main()
