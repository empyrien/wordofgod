"""Exploratory checks defined in followup.md. No running text is exported."""

import json
import math
import sys
from collections import Counter, defaultdict
from functools import lru_cache, reduce
from pathlib import Path

import numpy as np

from corpus import normalize, paragraphs, records
from partners import alpha, compare, coordinations, idx, keys, val

KNOWN = {"BB00017", "BB00031", "BB00067", "BB00090"}
FOUR = ("وجه", "يد", "جواد", "وهاب")
ALIASES = {p + a + w: w for p in ("", "و") for a in ("", "ال") for w in FOUR}


@lru_cache(None)
def fingerprint(w):
    v = [0] * len(alpha)
    for c in w:
        v[idx[c]] += 1
    return tuple(v)


def diff(a, b):
    return tuple(x - y for x, y in zip(fingerprint(a), fingerprint(b)))


def constraint(a, b):
    v = diff(a, b)
    d = reduce(math.gcd, v)
    if not d:
        return None
    if next(i for i in v if i) < 0:
        d = -d
    return tuple(i // d for i in v)


def influence(cache, k):
    # Presence, not frequency. Rebuild types so that removing works never
    # removes a type also attested in other works.
    pins = defaultdict(set)
    for line in open(cache, encoding="utf8"):
        pin, n, part, t = line.rstrip().split("\t")
        if part != "train" or pin[:2] != "BB":
            continue
        for _, u, v, _ in coordinations(t):
            if not (u.startswith("ال") and v.startswith("ال")):
                continue
            a, b = sorted([u[2:], v[2:]])
            if min(len(a), len(b)) < 2 or a == b or (a, b) == ("حب", "ود"):
                continue
            pins[a, b].add(pin)
    out = {}
    for name, drop in [("all", set()), ("without_four_works", KNOWN)]:
        rows = {p: [1, 1, 0] for p, ids in pins.items() if ids - drop}
        unique = {constraint(*p): p for p in sorted(rows)}
        unique.pop(None, None)
        single = {p: rows[p] for p in unique.values()}
        out[name] = {
            "types": compare(k, rows)[0]["all"],
            "constraints": compare(k, single)[0]["all"],
        }
    return out


def lists(words):
    for i in range(len(words) - 2):
        if not words[i + 1].startswith("و"):
            continue
        first = words[i]
        starts = [first]
        if i > 0 and words[i - 1] != "و" and first.startswith("و"):
            starts.append(first[1:])
        for start in starts:
            definite = start.startswith("ال")
            a = start.removeprefix("ال")
            if len(a) < 2 or val(a) < 0:
                continue
            seq = [a]
            seen = {fingerprint(a)}
            j = i + 1
            while j < len(words) and len(seq) < 4 and words[j].startswith("و"):
                if words[j] == "و":
                    j += 1
                    if j == len(words):
                        break
                    b = words[j]
                else:
                    b = words[j][1:]
                if b.startswith("ال") != definite:
                    break
                b = b.removeprefix("ال")
                if len(b) < 2 or val(b) < 0 or fingerprint(b) in seen:
                    break
                seen.add(fingerprint(b))
                seq.append(b)
                j += 1
                if len(seq) >= 3:
                    yield i + 1, tuple(seq)


def windows(words):
    occ = [(i, ALIASES[t]) for i, t in enumerate(words) if t in ALIASES]
    best = 0
    loc = None
    for i, _ in occ:
        found = list(dict.fromkeys(w for j, w in occ if i <= j < i + 25))
        if len(found) > best:
            best = len(found)
            loc = (i + 1, found)
        if best == 4:
            break
    return best, loc


def score(k, sets):
    s = np.zeros(k.shape[1], dtype=np.int64)
    for start in range(0, len(sets), 400):
        block = sets[start : start + 400]
        matches = np.ones((len(block), len(s)), dtype=bool)
        for j in range(1, len(block[0])):
            m = np.asarray([diff(row[0], row[j]) for row in block], dtype="f")
            assert np.abs(m).sum(1).max() < 16000
            matches &= m @ k == 0
        s += matches.sum(axis=0)
    return dict(
        types=len(sets),
        real=int(s[0]),
        median=float(np.median(s[1:])),
        q99=float(np.quantile(s[1:], 0.99)),
        p=float((s >= s[0]).mean()),
    )


def run(folder, cache):
    k = keys()
    out = dict(influence=influence(cache, k))
    groups = defaultdict(set)
    for author in ("BB", "BH"):
        counts = Counter()
        hits = []
        nearby = []
        for pin, _, raw in records(folder, author):
            counts["records"] += 1
            for n, par in enumerate(paragraphs(raw), 1):
                words = normalize(par).split()
                if not words:
                    continue
                counts["paragraphs"] += 1
                counts["words"] += len(words)
                for pos, seq in lists(words):
                    members = tuple(sorted(seq))
                    groups[author, len(seq)].add(members)
                    if pin not in KNOWN and author == "BB":
                        groups["other", len(seq)].add(members)
                    if len(set(map(val, seq))) == 1:
                        hits.append([pin, n, pos, seq, val(seq[0])])
                m, loc = windows(words)
                if m >= 3:
                    nearby.append([pin, n, *loc])
                counts["max_" + str(m)] += 1
        out[author] = dict(coverage=dict(counts), chains=sorted(hits), windows=sorted(nearby))
    out["key_comparison"] = {}
    for label in ["BB", "other", "BH"]:
        for n in (3, 4):
            out["key_comparison"][label + "_" + str(n)] = score(k, sorted(groups[label, n]))
    return out


if __name__ == "__main__":
    result = run(Path(sys.argv[1]), sys.argv[2])
    Path(sys.argv[3]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
