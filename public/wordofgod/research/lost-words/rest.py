"""The places of the Báb's that were not drawn: make their reading sheet, or score it. Written after the result was known.

Usage: python3 rest.py COLLECTION QURAN_JSON --write FOLDER   (sheet rest.txt, places-rest.csv)
       python3 rest.py COLLECTION QURAN_JSON                  (stretches-rest.csv from reader-C.csv and reader-D.csv)
"""
import csv
import json
import sys
from pathlib import Path

import extract
import match


def main():
    folder = Path(sys.argv[1])
    if "--write" in sys.argv:
        rows = [p for p in csv.DictReader(open(match.HERE / "places.csv", encoding="utf-8")) if p["kind"] == "bab" and p["first_step"] == "not drawn"]
        texts = {pin: raw for pin, _, raw in extract.inventory.records(folder, "BH") if pin in {p["pin"] for p in rows}}
        with open(Path(sys.argv[-1]) / "rest.txt", "w", encoding="utf-8") as f:
            for i, p in enumerate(rows, 1):
                p["id"], p["first_step"] = f"M{i:03}", "read"
                pieces, _, at, _ = extract.stream(texts[p["pin"]])
                a, b = at[int(p["cue_start"])], at[int(p["cue_end"]) - 1] + 1
                f.write(f"{p['id']}\n{' '.join(pieces[max(0, a - extract.BEFORE):b])} ⟦⟧ {' '.join(pieces[b:b + extract.AFTER])}\n\n")
        with open(match.HERE / "places-rest.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(len(rows))
        return
    A, B = match.reader("reader-C.csv"), match.reader("reader-D.csv")
    texts = {pin: raw for pin, _, raw in extract.inventory.records(folder, "BH")}
    bab = match.Source((p, s[1]) for p, s in extract.bab_streams(folder).items())
    limits, rows, drop = json.loads((match.HERE / "chance.json").read_text())["bab"], [], {}
    for p in csv.DictReader(open(match.HERE / "places-rest.csv", encoding="utf-8")):
        a, b = A[p["id"]], B[p["id"]]
        pieces, words, at, _ = extract.stream(texts[p["pin"]])
        keys, lo = extract.keyed(words), max(0, int(p["cue_start"]) - 25)
        why = "source" if not a["source"] == b["source"] == "B" else "not words" if not a["kind"] == b["kind"] == "W" else None
        if not why:
            x, y = (match.locate(keys[lo:int(p["cue_end"]) + extract.AFTER + 5], r["first"], r["last"]) for r in (a, b))
            why = "not located" if not x or not y else "short" if min(x[1], y[1]) - max(x[0], y[0]) < 6 else None
        if why:
            drop[why] = drop.get(why, 0) + 1
            continue
        s, e = lo + max(x[0], y[0]), lo + min(x[1], y[1])
        score, _ = bab.best(keys[s:e])
        rows.append(dict(id=p["id"], kind="bab", pin=p["pin"], paragraph=p["paragraph"], words=e - s, start=s, score=round(score, 3),
                         verdict=match.verdict(score, limits[match.size(e - s)]), letters=a["letters"] + b["letters"], text=" ".join(pieces[at[s]:at[e - 1] + 1])))
    with open(match.HERE / "stretches-rest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), drop)


if __name__ == "__main__":
    main()
