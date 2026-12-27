"""Audit interposed quotations. Outputs contain positions and counts only.
python3 -B returns.py RAW QURAN_JSON SIMPLE_CLEAN OUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path

import claude_returns as cr
from moon_limits import source
from numeral_advice import alphabet, records, write


def neighbours(rows, q):
    # Independently mark the same quotations, looking only at the two neighbours.
    # No skip settles a search in this version.
    vocab = {}
    seeds = {}
    tr = []
    for (s, v), t in sorted(q.items()):
        h = s * 1000 + v
        ww = list(filter(None, map(cr.fold, t)))
        vocab[h] = set(ww)
        tr.extend((w, h) for w in ww)
    for j in range(len(tr) - 3):
        w, r = zip(*tr[j : j + 4])
        v = r[0] if r[0] == r[-1] else 0
        seeds[w] = v if seeds.get(w, v) == v else 0
    cache = {}
    ans = []
    n = 0
    for pin, f, _, b, words in rows:
        for w in set(words):
            if w not in cache:
                cache[w] = cr.fold(w)
        loc = [i for i, w in enumerate(words) if cache[w]]
        a = [cache[words[i]] for i in loc]
        runs = cr.quotations(a, seeds, vocab)
        n += len(runs)
        for i, x in enumerate(runs):
            for j in range(i + 1, len(runs)):
                y = runs[j]
                if y[2] - x[3] > cr.WINDOW:
                    break
                if y[0] == x[1] + 1:
                    move = "next"
                    h = x[1]
                elif y[1] == x[0] - 1:
                    move = "previous"
                    h = y[1]
                else:
                    continue
                if cr.interposed(a, vocab, x, y):
                    start = loc[x[3] - 1] + 1
                    stop = loc[y[2]]
                    ans.append(
                        dict(
                            pin=pin,
                            family=f,
                            move=move,
                            cited=x[:2],
                            returned=y[:2],
                            boundary=h,
                            gap=(start, stop),
                            paragraphs=[bisect_right(b, i) + 1 for i in (start - 1, stop)],
                        )
                    )
                break
    return n, ans


def collapse(events, barred, exclusive):
    owners = {}
    cells = Counter()
    seen = defaultdict(set)
    for e in events:
        f = e["family"]
        h = e["boundary"]
        seen[h].add(f)
        cells[f, h] += 1 if e["move"] == "next" else -1
    votes = Counter()
    details = []
    for (f, h), x in sorted(cells.items()):
        if not x or f in barred or (exclusive and len(seen[h]) > 1):
            continue
        if owners.setdefault(h, f) != f:
            continue
        votes[f] += 1 if x > 0 else -1
        details.append((f, h, x))
    p = sum(x > 0 for x in votes.values())
    m = sum(x < 0 for x in votes.values())
    n = p + m
    a, c = [sum(comb(n, i) for i in range(j, n + 1)) / 2**n for j in (p, m)]
    verdict = (
        "TOO_LITTLE_EVIDENCE"
        if n < 20
        else "CONTROL_PASS"
        if a <= 0.01
        else "STRICT_NEGATIVE"
        if c <= 0.01
        else "FAIL"
    )
    return [len(details), p, m, len(votes) - n, a, c, verdict], details, votes


def run(r, j, t, o, d):
    assert (
        sha256(Path(cr.__file__).read_bytes()).hexdigest()
        == "ca2d4cad3696aeda030c4ed42a86cb05f0d6456f841da279440a05ed43d775c4"
    )
    assert cr.selftest()
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    _, v = alphabet(r)
    rows = [(p, f, l, b, [v[y] for y in a]) for p, f, l, b, a in records(r, ("BB", "BH"))]
    byid = {p: w for p, _, _, _, w in rows}
    out = []
    det = []
    pos = []
    audit = []
    qset = source(j, t)
    for orth in ("simple", "json"):
        q = qset[orth]
        full = cr.run(rows, q)
        n, nb = neighbours(rows, q)
        assert full["quotations"] == n
        for mode, ee in [("submitted", full["positions"]), ("neighbours", nb)]:
            for i, e in enumerate(ee, 1):
                a, b = e["gap"]
                l, h = e["paragraphs"]
                pos.append(
                    [
                        orth,
                        mode,
                        i,
                        e["pin"],
                        e["family"],
                        l,
                        h,
                        a,
                        b + 1,
                        b - a,
                        *e["cited"],
                        *e["returned"],
                        e["move"],
                        e["boundary"],
                    ]
                )
            for panel in ("both", "BB", "BH"):
                ev = [e for e in ee if panel == "both" or e["pin"].startswith(panel)]
                bc = {f for p, f, _, _, _ in rows if p.startswith(cr.MOTIVATING)}
                counts = Counter(e["move"] for e in ev)
                for exc in [False, True] if mode == "neighbours" else [False]:
                    base = [orth, mode, panel, "only" if exc else "first"]
                    score, parts, votes = collapse(ev, bc, exc)
                    if panel == "both" and mode == "submitted":
                        assert dict(votes) == full["votes"] and score[4:] == [
                            full[k] for k in ["p_next", "p_against", "verdict"]
                        ]
                    det.extend([*base, f, h, x, votes[f]] for f, h, x in parts)
                    out.append(
                        [
                            *base,
                            n if panel == "both" else "",
                            *(counts[k] for k in ("next", "previous", "skip")),
                            *score,
                        ]
                    )
                    if orth == "simple":
                        print(*out[-1], flush=True)
                if panel == "both" or mode != "submitted" or orth != "simple":
                    continue
                for mv in ("next", "previous", "skip"):
                    yy = [e for e in ev if e["move"] == mv]
                    if not yy:
                        continue
                    for label, sel in [
                        ("first", lambda e: 0),
                        ("longest", lambda e: e["gap"][0] - e["gap"][1]),
                    ]:
                        z = min(yy, key=lambda e: (sel(e), e["pin"], e["gap"]))
                        p = z["pin"]
                        a, b = z["gap"]
                        w = byid[p]
                        audit.append(
                            [
                                panel,
                                mv,
                                label,
                                p,
                                *z["paragraphs"],
                                a,
                                b + 1,
                                b - a,
                                *z["cited"],
                                *z["returned"],
                                " ".join(w[max(0, a - 20) : a]),
                                " ".join(w[a:b]),
                                " ".join(w[b : b + 20]),
                            ]
                        )
    write(
        o,
        "returns-scores",
        "source rule panel shared quotes_pooled next previous skip boundaries positive negative tied p_next p_against program",
        out,
    )
    write(o, "returns-votes", "source rule panel shared family verse score net", det)
    write(
        o,
        "returns-events",
        "source rule event pin family para_left para_right last_word first_word gap from_first from_last to_first to_last movement boundary",
        pos,
    )
    write(
        d,
        "returns-read",
        "panel movement selection pin left right start stop gap from_first from_last to_first to_last before between after",
        audit,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
