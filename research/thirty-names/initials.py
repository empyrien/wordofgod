"""Consecutive responses to calls, keeping all occurrences including failures."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import c, normalized, raw_rows  # noqa:E402
from openings import save  # noqa:E402

H = tuple("ابتثجحخدذرزسشصضطظعغفقكلمنوهي")
A = tuple("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")
assert len(set(A)) == len(H) == len(A) == 28 and set(A) == set(H)


def plus(s):
    i = s.index("ي")
    return s[:i] + ("لا", "ا") + s[i:]


BASIC = dict(hija28=H, abjad28=A, hija30=plus(H), abjad30=plus(A))
ORDERS = {**BASIC, **{k + "_back": v[::-1] for k, v in BASIC.items()}}
MARKS = {p + "يا" for p in ("", "و", "ف")}
BY = {p + "باسمك" for p in ("", "و", "ف")}
PLAIN = {"ya", "by", "by_ya"}


def streams(w):
    marked = defaultdict(list)
    words = defaultdict(list)
    if len(w) < 9:
        return
    for i in range(len(w) - 1):
        v = w[i]
        if len(v) >= 2:
            words[v].append(i + 1)
        if v in MARKS:
            marked["ya"].append(i + 1)
        if v in BY:
            if w[i + 1] in MARKS:
                if i + 2 < len(w):
                    marked["by_ya"].append(i + 2)
                    marked["by"].append(i + 2)
            else:
                marked["by"].append(i + 1)
    for kind, seq in marked.items():
        if len(seq) >= 8:
            yield kind, "", seq
    for label, seq in words.items():
        if len(seq) >= 8:
            yield "other", label, seq


def bare(t):
    return t[2:] if t.startswith("ال") and len(t) > 2 else t


def seqcode(items):
    return "".join(t[0] for t in items)


def diff(s, ordr):
    return [
        i + 1
        for i, (t, k) in enumerate(zip(s, ordr, strict=True))
        if not t.startswith(k)
    ]


def full(items, text, order):
    # With <=3 differences at least one of 4 disjoint 7-position blocks must
    # match, even if the lam-alif position also needs a second letter.
    n = len(order)
    length = len(items)
    if length < n:
        return
    code = seqcode(order)
    candidates = set()
    for off in range(0, 28, 7):
        b = code[off : off + 7]
        start = off
        while (h := text.find(b, start)) != -1:
            if h - off + n <= length:
                candidates.add(h - off)
            start = h + 1
    for i in sorted(candidates):
        d = diff(items[i : i + n], order)
        if len(d) <= 3:
            yield i, d


def runindex(orders):
    lookup = defaultdict(list)
    for label, order in orders.items():
        pattern = seqcode(order)
        for j in range(len(order) - 7):
            lookup[pattern[j : j + 8]].append((label, j))
    return lookup


INDEX = runindex(ORDERS)


def short(items, text, lookup=INDEX, orders=ORDERS):
    for i in range(len(items) - 7):
        for label, j in lookup.get(text[i : i + 8], ()):
            order = orders[label]
            if i and j and items[i - 1].startswith(order[j - 1]):
                continue
            h = 0
            while (
                i + h < len(items)
                and j + h < len(order)
                and items[i + h].startswith(order[j + h])
            ):
                h += 1
            if h >= 8:
                yield i, label, j, h


def census(base, school, out):
    counts = defaultdict(Counter)
    two = defaultdict(Counter)
    longrows = []
    runs = []
    originals = {}
    for pin, paras in raw_rows(base, school):
        for p, raw in paras:
            w = normalized(raw).split()
            for kind, mark, ix in streams(w):
                orig = [w[i] for i in ix]
                if pin == "BB00038" and p == 77 and kind == "by_ya":
                    originals = dict(
                        pin=pin, p=p, words=orig, index=[i + 1 for i in ix]
                    )
                panel = pin[:2]
                cc = counts[panel, kind]
                cc["streams"] += 1
                cc["calls"] += len(ix)
                for n in (8, 28, 30):
                    if len(ix) >= n:
                        cc[f"lists{n}"] += 1
                        cc[f"windows{n}"] += len(ix) - n + 1
                if kind in PLAIN:
                    for token in orig:
                        t = bare(token)
                        if t[0] in "بر":
                            two[panel, kind][t] += 1
                for policy, items in (
                    ("written", orig),
                    ("strip", list(map(bare, orig))),
                ):
                    text = seqcode(items)

                    def row(label, i, h):
                        return dict(
                            pin=pin,
                            p=p,
                            kind=kind,
                            mark=mark,
                            policy=policy,
                            order=label,
                            list_size=len(ix),
                            first=i + 1,
                            n=h,
                            start=ix[i] + 1,
                            end=ix[i + h - 1] + 1,
                            positions=" ".join(str(r + 1) for r in ix[i : i + h]),
                            readings=" ".join(orig[i : i + h]),
                        )

                    if len(items) >= 28:
                        for label, o in ORDERS.items():
                            for start, errors in full(items, text, o):
                                longrows.append(
                                    dict(
                                        **row(label, start, len(o)),
                                        errors=len(errors),
                                        incorrect=" ".join(map(str, errors)),
                                    )
                                )
                    for start, label, j, h in short(items, text):
                        runs.append(dict(**row(label, start, h), letter=j + 1))

    def stable(rows):
        return sorted(
            rows,
            key=lambda r: (
                r["pin"],
                r["p"],
                r["start"],
                r["kind"],
                r["mark"],
                r["policy"],
                r["order"],
                r["n"],
            ),
        )

    totals = [
        dict(
            panel=panel,
            kind=kind,
            **{
                z: d[z]
                for z in "streams calls lists8 lists28 lists30 windows8 windows28 windows30".split()
            },
        )
        for (panel, kind), d in sorted(counts.items())
    ]
    other = [
        dict(panel=panel, kind=kind, initial=t[0], word=t, n=v)
        for (panel, kind), d in sorted(two.items())
        for t, v in sorted(d.items(), key=lambda x: (x[0][0], -x[1], x[0]))
    ]
    c.write(out / "totals.csv", totals)
    c.write(out / "full.csv", stable(longrows))
    c.write(out / "runs.csv", stable(runs))
    c.write(out / "alternatives.csv", other)
    save(out / "source.json", originals)
    return originals, longrows, runs, totals


if __name__ == "__main__":
    src, ls, rs, ts = census(*map(Path, sys.argv[1:]), HERE)
    print(len(ls), len(rs), len(ts), src)
