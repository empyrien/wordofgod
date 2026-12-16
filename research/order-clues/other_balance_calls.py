"""Make four-word predictions without inspecting any ensuing contact.
Each candidate must be in a document outside the one being predicted. No disjoint train/test claim.
"""

from collections import defaultdict, Counter
from pathlib import Path
from hashlib import sha256
from sys import intern
import sys
from stage import read
from circle_text import conjunctions
from paired import C1, C2
from balance_score import openiti
from next_prayers import OMIT
from number_lookup import write
from positions import val

HALVES = {tuple(t.split()) for t in (C1, C2)}
LABELS = (
    "arithmetic_and_word",
    "lower",
    "upper",
    "word_only",
    "number_only",
    "reprise",
    "both_rules",
)
FIELDS = ["record", "paragraph", "word", "input_id"] + list(LABELS)


def rows(cls, cache, extra, folder):
    reader = openiti(folder) if cls == "IT" else read(extra if cls == "AB" else cache)
    for k, n, t in reader:
        if k[:2] != cls or k in OMIT or k == "BB00032":
            continue
        yield k, n, tuple(map(intern, conjunctions(t).split()))


def masks(w):
    for j in range(len(w) - 3):
        if len(w[j]) + len(w[j + 1]) + len(w[j + 2]) + len(w[j + 3]) != 19:
            continue
        x = w[j : j + 4]
        if x not in HALVES and val("".join(x)) > 0:
            yield j, x


def build(cls, paths):
    found = defaultdict(set)
    for k, n, w in rows(cls, *paths):
        for j, x in masks(w):
            found[x].add(k)
    # Keys numbered from 1, in traversal order. Only 0, 1 and 2+ matter in lookups.
    ids = {x: i for i, x in enumerate(found, 1)}
    reverse = [None] + list(found)
    return found, ids, reverse


def total(s):
    return val("".join(s))


def attrs(x):
    t = total(x)
    return [(x[2], t), (x[2],), (t,), (x[2], x[0]), (x[2], x[0], t)]


def queries(x):
    p = val(x[0]) + val(x[1])
    goal = total(x) + 2 * p
    z = x[2]
    y = z[1:] if z.startswith("و") and len(z) > 1 else None
    return [(z, goal), (z, goal - 1), (z, goal + 1), (z,), (goal,), (z, y), (z, y, goal)]


def aggregate(found, ids):
    # Every possible candidate in the class, minus those unique to one record.
    # Subtracting the id totals is safe when one eligible candidate remains.
    global_counts = {}
    unavailable = defaultdict(dict)
    for x, places in found.items():
        key = ids[x]
        extra = unavailable[next(iter(places))] if len(places) == 1 else None
        for a in attrs(x):
            c, s = global_counts.get(a, (0, 0))
            global_counts[a] = c + 1, s + key
            if extra is not None:
                c, s = extra.get(a, (0, 0))
                extra[a] = c + 1, s + key
    return global_counts, unavailable


def shortlist(x, k, found, ids, all_counts, unavailable):
    drop = unavailable.get(k, {})
    self_id = ids[x]
    support = len(found[x]) > 1
    own = set(attrs(x))
    out = []
    for q in queries(x):
        n, s = all_counts.get(q, (0, 0))
        c, u = drop.get(q, (0, 0))
        repeat = int(support and q in own)
        count = n - c - repeat
        assert count >= 0
        out.append(s - u - repeat * self_id if count == 1 else (0 if count == 0 else -1))
    return out


def run(paths, folder):
    root = Path(folder)
    root.mkdir(exist_ok=True, parents=True)
    result = {}
    for cls in ["BH", "BB", "AB", "IT"]:
        found, ids, rev = build(cls, paths)
        totals = aggregate(found, ids)
        local = root / (cls + ".calls")
        forms = root / (cls + ".lexicon")
        with forms.open("w", encoding="utf-8", newline="") as s:
            for i, x in enumerate(rev[1:], 1):
                s.write(str(i) + "\t" + " ".join(x) + "\t" + ",".join(sorted(found[x])) + "\n")
        counts = Counter()
        unique = {v: set() for v in LABELS}
        with local.open("w", encoding="utf-8", newline="") as f:
            for k, n, w in rows(cls, *paths):
                for j, x in masks(w):
                    # Only the existence of four more words is used here.
                    if j + 8 > len(w):
                        continue
                    ans = shortlist(x, k, found, ids, *totals)
                    counts["cases"] += 1
                    for label, a, q in zip(LABELS, ans, queries(x)):
                        if a < 0:
                            counts[label + "_ambiguous"] += 1
                        if a > 0:
                            y = rev[a]
                            assert y != x and q in attrs(y) and len(found[y] - {k}) > 0
                            counts[label] += 1
                            unique[label].add((ids[x], a))
                    f.write("\t".join(map(str, [k, n, j + 1, ids[x], *ans])) + "\n")
        result[cls] = dict(
            words4=len(found),
            counts=counts,
            distinct_predictions={k: len(v) for k, v in unique.items()},
            order_sha256=sha256(local.read_bytes()).hexdigest(),
            source_sha256=sha256(forms.read_bytes()).hexdigest(),
        )
        del found, ids, rev, totals, unique
    return dict(fields=FIELDS, files=result)


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
