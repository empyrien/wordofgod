"""Deduplicate the invocations and test the full words in other sources."""

from collections import Counter
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

from mean import K, encode, criteria, diagnostics
from omissions import rows_for, wordsums, digest
from nineteen_titles import STOP, segments
from sentences import alpha, save, normalize
from six_orders import sets
from two_scales import num
from witness import old
from refrain_factor import keys

THREE = tuple("الاقدس الامنع الاعز".split())
A = ("العلي", "الاعلي")
B = ("البهي", "الابهي")
G = "الله"
OPEN = {"بسم", "باسم"}
ORDERS = tuple(permutations(THREE))


def measured(t):
    v = list(map(num, t))
    return dict(values=v, total=sum(v), residual=sum(v) - len(v) * v[-2])


def identify(t):
    if len(t) == 6 and t[0] == G and t[-2:] == A and t[1:4] in ORDERS:
        return 1 + ORDERS.index(t[1:4])


def legacy(folder, key):
    old(folder, key)
    # Blank and page-marker lines cannot provide ends across a line.
    for j, ln in enumerate((folder / f"{key}.txt").read_text().splitlines(), 1):
        if ln.strip():
            yield key, j, normalize(ln)


def hunt(rows):
    # Record every location of the known permutations whether or not preceded
    # by the preposition. Directions for a new example require the whole cue.
    hits = []
    trials = []
    for k, n, t in rows:
        if not ("الله" in t and ("الاعلي" in t or "الابهي" in t)):
            continue
        w = t.split()
        runs = {(i, len(r)) for i, r in segments(w, STOP) if len(r) == 6}
        for i, word in enumerate(w):
            if word != G or i + 6 > len(w):
                continue
            v = tuple(w[i : i + 6])
            if v[-2:] not in (A, B):
                continue
            mark = identify(v)
            pre = w[i - 1] if i and w[i - 1] in OPEN else None
            whole = i + 6 == len(w)
            stop = (i, 6) in runs
            site = dict(
                record=k,
                n=n,
                at=i + 1,
                order=mark,
                boundary=whole,
                isolated=(i == 1 and whole),
                six=stop,
                cue=pre,
            )
            if mark:
                hits.append(site)
            if not pre or not (whole or stop):
                continue
            trial = dict(
                **site,
                end="A" if v[-2:] == A else "B",
                key=digest(v),
                distinct=len(set(v)) == 6,
                all_definite=all(
                    m.startswith("ال") and len(m) > 2 and m not in STOP for m in v
                ),
            )
            trial.update(
                with_g=measured(v),
                titles=measured(v[1:]),
                with_pre=measured((pre,) + v),
            )
            trials.append(trial)
    counts = {}
    for mode in ("boundary", "six"):
        counts[mode] = {}
        for lab in ("A", "B"):
            fresh = [
                e for e in trials if not e["order"] and e[mode] and e["end"] == lab
            ]
            counts[mode][lab] = dict(
                n=len(fresh),
                distinct=len({e["key"] for e in fresh}),
                passed={
                    h: sum(e[h]["residual"] == 0 for e in fresh)
                    for h in ("with_g", "titles", "with_pre")
                },
            )
    return dict(
        orders={j: sum(a["order"] == j for a in hits) for j in range(1, 7)},
        locations=hits,
        trials=trials,
        summary=counts,
    )


def collapse(collection):
    mem = {}
    pen = {}
    fixed = {}
    for t in sorted(collection):
        ids = tuple(sorted(t))
        mem.setdefault(ids, t)
        pen.setdefault((ids, t[-2]), t)
        if G not in t:
            fixed.setdefault((ids, t[-2]), t)
    return dict(
        member=list(mem.values()),
        penult=list(pen.values()),
        no_allah=list(fixed.values()),
    )


def recheck(data, n=K):
    cols = collapse(data)
    index = sorted(data)
    selectors = {
        name: [index.index(t) for t in sequences] for name, sequences in cols.items()
    }
    full = np.array([encode(t) for t in index])
    sizes = {key: len(x) for key, x in cols.items()}
    out = {}
    for label, seed, restricted in (("matched", 182641, True), ("free", 182642, False)):
        a = keys(n, seed, restricted)
        scores = {key: np.zeros(len(a), dtype=np.int32) for key in cols}
        for lo in range(0, len(a), 300):
            block = a[lo : lo + 300]
            values = (block @ full.reshape(-1, len(alpha)).T).reshape(
                len(block), len(index), 6
            )
            v = criteria(values)
            for key, p in selectors.items():
                scores[key][lo : lo + len(block)] = v[
                    :, p, 2 if key == "member" else 0
                ].sum(axis=1)
        out[label] = {key: diagnostics(v) for key, v in scores.items()}
    return dict(n=sizes, tables=out)


def validate():
    positives = ["بسم الله " + " ".join(seq + A) for seq in ORDERS]
    off = "بسم الله القادر المقتدر الكبير العلي الاعلي"
    y = hunt(
        [
            ("a", i, t)
            for i, t in enumerate([*positives, off, off + " قل", off + " المجيد"], 1)
        ]
    )
    assert len(y["locations"]) == 6 and len(y["trials"]) == 8
    assert (
        y["summary"]["boundary"]["A"]["n"] == 1 and y["summary"]["six"]["A"]["n"] == 2
    )
    assert all(e["with_g"]["residual"] == 0 for e in y["trials"] if e["order"])
    assert all(e["with_pre"]["residual"] != 0 for e in y["trials"] if e["order"])
    assert len(collapse([tuple(v.split()[1:]) for v in positives])["penult"]) == 1


def run(folder, original, related, path, old_docs):
    validate()
    source = {}
    eligible = set()
    checks = {}
    for label, stream in sets(folder, original, related, path):
        rows = list(stream)
        source[label] = hunt(rows)
        if label not in ("BB", "BH", "AB", "Q"):
            continue
        six = {x for x in rows_for(rows) if len(x) == len(set(x)) == 6}
        if label in ("BH", "BB"):
            eligible.update(six)
        tally = Counter()
        for t in six:
            vals = wordsums(t)
            before = criteria(np.array(vals))
            full = list(map(num, t))
            assert full == [v + 31 for v in vals]
            after = criteria(np.array(full))
            assert all(before[j] == after[j] for j in (0, 2))
            tally["total"] += 1
            tally["member"] += int(after[2])
            tally["penult"] += int(after[0])
        checks[label] = dict(tally)
    for name in ("ahm", "at"):
        source[name] = hunt(legacy(Path(old_docs), name))
    return dict(
        orders=ORDERS, documents=source, tests=checks, collapsed=recheck(eligible)
    )


if __name__ == "__main__":
    save(Path(sys.argv[6]) / "two-means.json.gz", run(*sys.argv[1:6]))
