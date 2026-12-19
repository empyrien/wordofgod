"""Compare the stretches that both readers marked with the source they are said to come from.

Usage: python3 match.py COLLECTION QURAN_JSON --chance     chance scores and thresholds, before the readers' answers are used
       python3 match.py COLLECTION QURAN_JSON              the third step and the two tests
Reads places.csv, reader-A.csv and reader-B.csv. Writes chance.json, stretches.csv and result.json.
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import extract

HERE = extract.HERE
CLASSES = [(6, 9), (10, 14), (15, 24), (25, 90)]
DRAWS, CHANCE, SEED = 9999, 2000, 20261215


class Source:
    """One long list of words with an index, for finding the place most like a stretch."""

    def __init__(self, streams):
        self.keys, self.where, self.at = [], [], defaultdict(list)
        for name, keys in streams:
            for i, k in enumerate(keys):
                self.at[k].append(len(self.keys))
                self.keys.append(k)
                self.where.append((name, i))
            self.keys += [None] * 100
            self.where += [None] * 100

    def best(self, q, skip=None, many=False):
        """(score, start) of the best window; with many, the best window for each text of the source."""
        n, votes = len(q), Counter()
        for i, k in enumerate(q):
            hits = self.at.get(k, ())
            if 0 < len(hits) <= 6000:
                for h in hits:
                    votes[(h - i) // 8] += 1 / (1 + len(hits)) ** .5
        found = {}
        for b, _ in votes.most_common(400 if many else 60):
            lo = max(0, b * 8 - 6)
            hi = lo + int(n * 4 / 3) + 14
            names = {w[0] for w in self.where[lo:hi] if w}
            if skip and skip in names:
                continue
            s, end = lcs(q, self.keys[lo:hi], int(n * 4 / 3) + 1)
            name = next((w[0] for w in self.where[lo + end:hi] if w), None)
            if name and s / n > found.get(name, (0, 0))[0]:
                found[name] = (s / n, lo + end)
        if many:
            return found
        return max(found.values(), default=(0.0, 0))


def lcs(a, b, width):
    """Most words of a that stand in the same order in some window of the given width in b, with the window's start."""
    best = (0, 0)
    for s in range(0, max(1, len(b) - width + 1), 3):
        w = b[s:s + width]
        prev = [0] * (len(w) + 1)
        for x in a:
            cur = [0]
            for j, y in enumerate(w):
                cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
            prev = cur
        if prev[-1] > best[0]:
            best = (prev[-1], s)
    return best


def size(n):
    return next(i for i, (a, b) in enumerate(CLASSES) if a <= n <= b)


def verdict(score, limits):
    if score >= .6 and score > limits["p99"]:
        return "found"
    if score <= limits["p95"] or score < .4:
        return "not found"
    return "unclear"


def chance(folder, sources):
    rng, prose = random.Random(SEED), []
    for pin, _, raw in extract.inventory.records(folder, "BH"):
        _, words, _, _ = extract.stream(raw)
        body = " ".join(words)
        near = set()
        for c in extract.CUES.values():
            for m in c.finditer(body):
                k = body.count(" ", 0, m.start())
                near.update(range(k - 100, k + 100))
        if len(words) > 120:
            prose.append((pin, extract.keyed(words), near))
    weights, out = [len(p[1]) for p in prose], {k: [] for k in sources}
    for a, b in CLASSES:
        scores = {k: [] for k in sources}
        while len(scores["bab"]) < CHANCE // len(CLASSES):
            _, keys, near = rng.choices(prose, weights)[0]
            n = rng.randint(a, min(b, 60))
            i = rng.randrange(len(keys) - n)
            if i in near or i + n in near:
                continue
            for k, src in sources.items():
                scores[k].append(src.best(keys[i:i + n])[0])
        for k, s in scores.items():
            s.sort()
            out[k].append(dict(words=[a, b], n=len(s), median=round(s[len(s) // 2], 3), p95=round(s[int(.95 * len(s))], 3), p99=round(s[int(.99 * len(s))], 3)))
    return out


def reader(name):
    out = {}
    with open(HERE / name, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["id"]] = {k: (v or "").strip() for k, v in r.items()}
    return out


def locate(keys, first, last):
    """Word positions of a marked stretch in the extract."""
    f, e = (extract.keyed([w for w in extract.re.findall("[ء-ي]+", extract.text.bare(x).replace("‌", "")) if w not in "وف"]) for x in (first, last))
    if not f or not e:
        return None

    def spots(g):
        full = [i for i in range(len(keys) - len(g) + 1) if keys[i:i + len(g)] == g]
        return full or [i for i in range(len(keys) - len(g) + 1) if sum(x == y for x, y in zip(keys[i:], g)) >= len(g) - 1 >= 2]
    a = spots(f)
    if not a:
        return None
    b = [i + len(e) for i in spots(e) if i + len(e) >= a[0] + len(f)]
    return (a[0], b[0]) if b else None


def main():
    folder = Path(sys.argv[1])
    sources = {"bab": Source((p, s[1]) for p, s in extract.bab_streams(folder).items()),
               "quran": Source([("Q", extract.quran_keys(sys.argv[2])[0])])}
    if "--chance" in sys.argv:
        out = chance(folder, sources)
        (HERE / "chance.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out))
        return
    limits = json.loads((HERE / "chance.json").read_text())
    with open(HERE / "places.csv", newline="", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    A, B = reader("reader-A.csv"), reader("reader-B.csv")
    texts = {}
    for pin, _, raw in extract.inventory.records(folder, "BH"):
        pieces, words, at, _ = extract.stream(raw)
        texts[pin] = (pieces, extract.keyed(words), at)
    baha = Source((p, t[1]) for p, t in texts.items())
    want, drop, rows = {"bab": "B", "quran": "Q"}, Counter(), []
    for p in places:
        if p["first_step"] != "read":
            continue
        a, b = A[p["id"]], B[p["id"]]
        why = None
        if a["source"] != want[p["kind"]] or b["source"] != want[p["kind"]]:
            why = "source"
        elif a["kind"] != "W" or b["kind"] != "W":
            why = "not words"
        else:
            pieces, keys, at = texts[p["pin"]]
            c = int(p["cue_start"])
            lo, hi = max(0, c - 25), int(p["cue_end"]) + extract.AFTER + 5
            x, y = (locate(keys[lo:hi], r["first"], r["last"]) for r in (a, b))
            if not x or not y:
                why = "not located"
            else:
                s, e = lo + max(x[0], y[0]), lo + min(x[1], y[1])
                if e - s < 6:
                    why = "short"
        if why:
            drop[p["kind"], why] += 1
            continue
        q = keys[s:e]
        lim = limits[p["kind"]][size(len(q))]
        score, pos = sources[p["kind"]].best(q)
        others = {k: v for k, v in baha.best(q, skip=p["pin"], many=True).items() if v[0] >= .8}
        rows.append(dict(id=p["id"], kind=p["kind"], pin=p["pin"], paragraph=p["paragraph"], words=len(q), start=s, score=round(score, 3),
                         verdict=verdict(score, lim), nearest=(sources[p["kind"]].where[pos] or ("", 0))[0], other_texts=len(others),
                         others=" ".join(sorted(others)[:12]), letters=a["letters"] + b["letters"], text=" ".join(pieces[at[s]:at[e - 1] + 1])))
    with open(HERE / "stretches.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    # test 1: share not found among all places with quoted words, the first step included, weighted for the draw
    unit = []
    for kind in want:
        mine = [p for p in places if p["kind"] == kind]
        read, rest = (sum(p["first_step"] == s for p in mine) for s in ("read", "not drawn"))
        weight = (read + rest) / read
        unit += [(kind, p["pin"], 1.0, 0.0) for p in mine if p["first_step"] == "found"]
        unit += [(kind, r["pin"], weight, weight * (r["verdict"] == "not found")) for r in rows if r["kind"] == kind]

    def gap(units):
        t = Counter()
        for k, _, w, m in units:
            t[k, "w"] += w
            t[k, "m"] += m
        return t["bab", "m"] / max(t["bab", "w"], 1e-9) - t["quran", "m"] / max(t["quran", "w"], 1e-9), t
    seen, totals = gap(unit)
    # kinds are dealt again among clusters, a cluster being all places of one kind in one text
    cl = defaultdict(list)
    for u in unit:
        cl[u[0], u[1]].append(u)
    names, kinds, rng = list(cl), [k for k, _ in cl], random.Random(SEED)
    hits = 0
    for _ in range(DRAWS):
        rng.shuffle(kinds)
        hits += gap([(k, p, w, m) for k, n in zip(kinds, names) for _, p, w, m in cl[n]])[0] >= seen - 1e-12
    out = dict(dropped={f"{k} {w}": n for (k, w), n in sorted(drop.items())}, verdicts={k: dict(Counter(r["verdict"] for r in rows if r["kind"] == k)) for k in want},
               share_not_found={k: round(totals[k, "m"] / totals[k, "w"], 3) for k in want}, p=(hits + 1) / (DRAWS + 1),
               not_found_in_other_texts_of_his={k: sum(r["verdict"] == "not found" and r["other_texts"] > 0 for r in rows if r["kind"] == k) for k in want},
               agreement={c: round(sum(A[i][c] == B[i][c] for i in A) / len(A), 3) for c in ("source", "kind", "letters")})
    (HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
