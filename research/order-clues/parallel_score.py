"""All clause positions including breaks. The fifth is scored on every call and also after two complete successes."""

from parallel_calls import pairs, nouns, NOUN, USED, digest
from verbs import rows
from number_lookup import write
from pathlib import Path
from hashlib import sha256
from collections import defaultdict, Counter
import sys, json

LOCK = "e15728dec32e5d185598f83217c32a4056e3a194396c73e6b7af692872288214"


def checks(pred, saw, indices):
    bits = [i < len(saw) and t == saw[i] for i, t in enumerate(pred)]
    return dict(
        first=bits[0],
        full=all(bits),
        mask=all(bits[j] for j in indices),
        right=sum(bits),
        n=len(bits),
    )


def evaluate(w, j, gap, mask, words):
    q = w[j + gap : j + 2 * gap]
    got = [w[j + n * gap : j + (n + 1) * gap] for n in (2, 3, 4)]
    a, b, d = words
    assert a[0] != q[0] and b[0] != q[0]
    scores = {
        label: checks(answer, saw, mask)
        for label, answer, saw in zip(["third", "fourth", "fifth"], words, got)
    }
    for label, x, y in (("both", a, b), ("reverse", b, a), ("repeat", q, q), ("alternate", a, d)):
        scores[label] = checks(x + y, got[0] + got[1], mask + tuple(gap + m for m in mask))
    scores["both"]["first"] = scores["third"]["first"] and scores["fourth"]["first"]
    for tag, z, e in [("reverse", b, a), ("repeat", q, q), ("alternate", a, d)]:
        scores[tag]["first"] = bool(got[1] and z[0] == got[0][0] and e[0] == got[1][0])
    return dict(
        scores=scores,
        cut_short=[len(u) != gap for u in got],
        counts=[len(mask), sum(s.count("سبح") for s in w[j : j + gap])],
        actual_fifth=got[2][0] if got[2] else None,
        repeat_fifth=bool(got[2] and got[2][0] == b[0]),
        pair_span=digest(got[:2]),
    )


def summarize(items):
    out = {}
    for fresh in ("all", "fresh"):
        for mode in ("exact", "add_w"):
            for z in ("قدس", "حمد"):
                for n in (1, 2):
                    a = [
                        r
                        for r in items
                        if (fresh == "all" or r[0] not in USED)
                        and (mode == "add_w" or not r[6])
                        and r[4] == z
                        and len(r[5]) >= n
                    ]
                    if not a:
                        continue
                    later = [r for r in a if r[-1]["scores"]["both"]["full"]]
                    first = {}
                    for r in later:
                        first.setdefault(r[0], r)
                    sub = Counter()
                    for tag, xs in [
                        ("cases", a),
                        ("after_both", later),
                        ("first_work", first.values()),
                    ]:
                        sub[tag] = len(xs)
                        sub[tag + "_records"] = len({r[0] for r in xs})
                        sub[tag + "_different"] = len({r[-1]["pair_span"] for r in xs})
                        sub[tag + "_repeat_fifth"] = sum(r[-1]["repeat_fifth"] for r in xs)
                        for r in xs:
                            scores = r[-1]["scores"]
                            for s, v in scores.items():
                                if tag != "cases" and s != "fifth":
                                    continue
                                for t, q in v.items():
                                    sub[tag + "_" + s + "_" + t] += q
                    out["_".join((fresh, mode, z, str(n)))] = sub
    return out


def run(paths, lock):
    b = Path(lock).read_bytes()
    assert sha256(b).hexdigest() == LOCK
    data = json.loads(b)
    by = defaultdict(list)
    for v in data["blocks"].values():
        for r in v:
            by[tuple(r[:2])].append(r)
    adj = defaultdict(list)
    for v in data["nouns"].values():
        for r in v:
            adj[tuple(r[:2])].append(r)
    result = defaultdict(list)
    nominal = defaultdict(list)
    bare = defaultdict(list)
    for _, k, i, w in rows(*paths):
        cls = k[:2]
        if (k, i) in by:
            calls = by.pop((k, i))
            z = list(pairs(w))
            assert len(calls) == len(z)
            for r, (j, g, v, m, add, words) in zip(calls, z):
                assert r[2:9] == [j + 1, g, v, list(m), add, digest(words), words[-1][0]]
                result[cls].append([*r, evaluate(w, j, g, m, words)])
        if (k, i) in adj:
            calls = adj.pop((k, i))
            z = list(nouns(w))
            assert len(calls) == len(z)
            for r, (j, idx, words) in zip(calls, z):
                assert r[2:5] == [j + 1, idx + 1, list(words)]
                saw = w[j + 2 : j + 2 + len(words)]
                # Reverse the order of full pairs, leaving each form grammatical.
                rev = sum((words[h : h + 2] for h in range(len(words) - 2, -1, -2)), ())
                alt = tuple("المحمدة" if t == "المقدسة" else t for t in words)
                nominal[cls].append(
                    [
                        *r,
                        [x == y for x, y in zip(words, saw)],
                        saw == words,
                        saw == rev,
                        saw == alt,
                    ]
                )
        if NOUN[0] in w or "و" + NOUN[0] in w:
            expected = tuple("و" + s for s in NOUN[1:])
            for j, x in enumerate(w):
                if x in (NOUN[0], "و" + NOUN[0]) and w[j + 1 : j + 4] == expected:
                    bare[cls].append([k, i, j + 1])
    assert not by and not adj
    return dict(
        locked=LOCK,
        stats={c: summarize(t) for c, t in result.items()},
        results=result,
        nominal=nominal,
        bare=bare,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
