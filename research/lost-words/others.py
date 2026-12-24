"""Look for the stretches that were not found, or unclear, in other typed texts. Written before the result was known.

Usage: python3 others.py COLLECTION QURAN_JSON TEXT [TEXT ...]
The texts are other typed copies of the Báb's works, as plain text or HTML. Writes others.csv.
"""
import csv
import html
import re
import sys
from pathlib import Path

import extract
import match


def name(source, start):
    return next((w[0] for w in source.where[start:start + 120] if w), "")


def main():
    folder, files = Path(sys.argv[1]), [Path(p) for p in sys.argv[3:]]
    streams = []
    for p in files:
        raw = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix != ".txt":
            raw = html.unescape(re.sub("<[^>]+>", " ", raw))
        streams.append((p.stem, extract.stream(raw.encode())[1]))
        print(p.stem, len(streams[-1][1]), "words")
    typed = match.Source((n, extract.keyed(w)) for n, w in streams)
    bab = match.Source((p, s[1]) for p, s in extract.bab_streams(folder).items())
    quran = match.Source([("Q", extract.quran_keys(sys.argv[2])[0])])
    texts = {pin: extract.keyed(extract.stream(raw)[1]) for pin, _, raw in extract.inventory.records(folder, "BH")}
    baha = match.Source(texts.items())
    rows = []
    for r in csv.DictReader(open(match.HERE / "stretches.csv", encoding="utf-8")):
        if r["verdict"] == "found":
            continue
        q = texts[r["pin"]][int(r["start"]):int(r["start"]) + int(r["words"])]
        a, b, c = typed.best(q), bab.best(q), quran.best(q)
        top = sorted(((v[0], k) for k, v in baha.best(q, skip=r["pin"], many=True).items()), reverse=True)[:4]
        rows.append(dict(id=r["id"], kind=r["kind"], pin=r["pin"], paragraph=r["paragraph"], words=r["words"], verdict=r["verdict"],
                         other_typed=round(a[0], 3), other_typed_text=name(typed, a[1]) if a[0] else "",
                         collection=round(b[0], 3), collection_text=name(bab, b[1]) if b[0] else "", quran=round(c[0], 3),
                         his_other_texts=" ".join(f"{k}:{s:.2f}" for s, k in top), text=r["text"]))
    with open(match.HERE / "others.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "stretches")


if __name__ == "__main__":
    main()
