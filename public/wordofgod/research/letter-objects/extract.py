"""Whose words does Bahá'u'lláh take apart by letters? Test 1 and the reading sample, after protocol.md.

Usage: python3 extract.py COLLECTION QURAN_JSON [--write FOLDER]
Prints test 1. With --write it writes test1.json and places.csv here and the reading sheet to FOLDER.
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
_spec = importlib.util.spec_from_file_location("marked_quotes_extract", HERE.parent / "marked-quotes" / "extract.py")
mq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mq)
sq, text = mq.sq, mq.text
SEED = 20261215
SAMPLE = 100
DRAWS = 100_000
CONTEXT = 40


def frame():
    with open(HERE.parent / "letter-meanings" / "passages.csv", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["author"] == "BH"]


def covered(baha, found):
    """Piece ranges (first, last) of the matches, by text and paragraph."""
    out = defaultdict(list)
    for m in found:
        at = baha[m["pin"]][1][m["paragraph"] - 1][1]
        out[m["pin"], m["paragraph"]].append((at[m["start"]], at[m["end"] - 1]))
    return out


def touches(ranges, a, b):
    return any(x <= b and y >= a for x, y in ranges)


def main():
    folder, qpath = Path(sys.argv[1]), sys.argv[2]
    qt, _, _ = text.quran(qpath)
    qset = set(sq.grams([text.key(t) for t in qt], mq.RUN))
    bab, baha = sq.load(folder, "BB"), sq.load(folder, "BH")
    found = mq.matches(bab, baha, qset)
    cov = covered(baha, found)
    rows = frame()
    windows = defaultdict(list)
    for r in rows:
        pieces = baha[r["text"]][1][int(r["paragraph"]) - 1][2]
        a, n = int(r["word"]), len(r["passage"].split())
        if pieces[a:a + n] != r["passage"].split():
            raise ValueError(f"passage {r['id']} does not match the collection")
        r["a"], r["b"] = a, a + n - 1
        windows[r["text"], int(r["paragraph"])].append((a, a + n - 1))
    score, shares, dropped = 0, [], 0
    for r in rows:
        r["touch"] = int(touches(cov[r["text"], int(r["paragraph"])], r["a"], r["b"]))
        n = r["b"] - r["a"] + 1
        hit = total = 0
        for p, (_, _, pieces) in enumerate(baha[r["text"]][1], 1):
            own = windows.get((r["text"], p), [])
            for s in range(0, len(pieces) - n + 1):
                if touches(own, s, s + n - 1):
                    continue
                total += 1
                hit += touches(cov[r["text"], p], s, s + n - 1)
        if total == 0:
            dropped += 1
            r["share"] = ""
            continue
        r["share"] = hit / total
        score += r["touch"]
        shares.append(r["share"])
    rng = random.Random(SEED)
    expected = sum(shares)
    sims = [sum(rng.random() < s for s in shares) for _ in range(DRAWS)]
    more = (sum(x >= score for x in sims) + 1) / (DRAWS + 1)
    fewer = (sum(x <= score for x in sims) + 1) / (DRAWS + 1)
    result = dict(frame=len(rows), texts=len({r["text"] for r in rows}), tested=len(shares), dropped=dropped,
                  touching=score, touching_all=sum(r["touch"] for r in rows), expected=round(expected, 2),
                  p_more=round(more, 5), p_fewer=round(fewer, 5), matches=len(found), draws=DRAWS)
    print(json.dumps(result, ensure_ascii=False))
    if "--write" not in sys.argv:
        return
    (HERE / "test1.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sample = random.Random(SEED).sample(rows, SAMPLE)
    for i, r in enumerate(sample, 1):
        r["place_id"] = f"P{i:03}"
    with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["place_id", "frame_id", "text", "paragraph", "first", "last", "touch", "share"])
        for r in sample:
            share = "" if r["share"] == "" else round(r["share"], 4)
            w.writerow([r["place_id"], r["id"], r["text"], r["paragraph"], r["a"], r["b"], r["touch"], share])
    out = Path(sys.argv[sys.argv.index("--write") + 1])
    with open(out / "sheet.txt", "w", encoding="utf-8") as f:
        for r in sample:
            paras = baha[r["text"]][1]
            p = int(r["paragraph"])
            pieces = paras[p - 1][2]
            left = [w for _, _, q in paras[max(0, p - 3):p - 1] for w in q + ["¶"]] + pieces[:r["a"]]
            right = pieces[r["b"] + 1:] + [w for _, _, q in paras[p:p + 3] for w in ["¶"] + q]
            body = " ".join(pieces[r["a"]:r["b"] + 1])
            f.write(f"{r['place_id']}\n{' '.join(left[-CONTEXT:])} ⟦{body}⟧ {' '.join(right[:CONTEXT])}\n\n")


if __name__ == "__main__":
    main()
