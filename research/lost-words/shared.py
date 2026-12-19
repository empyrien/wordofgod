"""Passages that stand word for word in two or more of Bahá'u'lláh's texts, are announced as the Báb's in at least two, and are in none of the Báb's texts.

Usage: python3 shared.py COLLECTION QURAN_JSON
Written after the result was known. Writes shared.csv.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import after  # repairs the Persian letters
import extract
import match

N, REACH = 6, 150


def main():
    folder = Path(sys.argv[1])
    bab = {p: s[1] for p, s in extract.bab_streams(folder).items()}
    known = {g for k in bab.values() for g in extract.grams(k, N)} | set(extract.grams(extract.quran_keys(sys.argv[2])[0], N))
    texts, after_cue = {}, {}
    for pin, _, raw in extract.inventory.records(folder, "BH"):
        pieces, words, at, par = extract.stream(raw)
        body = " ".join(words)
        near = set()
        for m in extract.CUES["bab"].finditer(body):
            e = body.count(" ", 0, m.end()) + 1
            near.update(range(e, e + REACH))
        texts[pin], after_cue[pin] = (pieces, words, extract.keyed(words), at, par), near
    where = defaultdict(set)
    for pin, t in texts.items():
        for i, g in enumerate(extract.grams(t[2], N)):
            if g not in known:
                where[g].add(pin)
    cued = defaultdict(set)
    for pin, near in after_cue.items():
        k = texts[pin][2]
        for i in near:
            g = tuple(k[i:i + N])
            if len(g) == N and g not in known and len(where[g]) >= 2:
                cued[g].add(pin)
    good = {g for g, p in cued.items() if len(p) >= 2 and len(where[g]) <= 14}
    rows, seen = [], set()
    for pin in sorted(texts, key=lambda p: -sum(tuple(texts[p][2][i:i + N]) in good for i in after_cue[p])):
        pieces, _, keys, at, par = texts[pin]
        hits = [i for i in sorted(after_cue[pin]) if tuple(keys[i:i + N]) in good]
        spans = []
        for i in hits:
            if spans and i <= spans[-1][1] + 3:
                spans[-1][1] = i + N
            else:
                spans.append([i, i + N])
        for a, b in spans:
            g = {tuple(keys[i:i + N]) for i in range(a, b - N + 1)} & good
            if b - a < 8 or len(g & seen) > len(g) / 2:
                continue
            seen |= g
            pins = sorted(set.union(*(where[x] for x in g)))
            rows.append(dict(words=b - a, texts=len(pins), announced_in=len(set.union(*(cued[x] for x in g))), language=after.language(" ".join(pieces[at[a]:at[b - 1] + 1])),
                             pin=pin, paragraph=par[a], all_texts=" ".join(pins), text=" ".join(pieces[at[a]:at[b - 1] + 1])))
    rows.sort(key=lambda r: (r["language"], -r["words"]))
    with open(match.HERE / "shared.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows))


if __name__ == "__main__":
    main()
