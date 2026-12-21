"""Test ordered, whole-word sequences against three historical letter inventories."""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import sys

import twelve as t
from passages import raw_rows, normalized, value
from openings import quran

GOALS = {k: value(s) for s, k in t.SETS.items()}
TARGETS = {tuple(t.base(w).split()): k for k, w in t.PHRASES.items()}


def rows(base, school, qfile):
    for k, ps in raw_rows(base, school):
        for i, s in ps:
            v = normalized(s).split()
            if v:
                yield k[:2], k, i, v
    for (s, v), tokens in quran(qfile).items():
        yield "Q", "Q" + str(s), v, tokens


@lru_cache(maxsize=100000)
def cooked(w):
    one = t.base(w)
    two = w.translate(t.SECOND)
    return one, two, value(one), value(two) if one != two else value(one)


def consider(mode, k, p, words, vals, d, exact, hits, short):
    n = len(words)
    d["all"] += max(0, n - 3)
    pref = [0]
    invalid = [0]
    codes = [0]
    for w, v in zip(words, vals, strict=True):
        pref.append(pref[-1] + len(w))
        invalid.append(invalid[-1] + int(v is None or not w))
        codes.append(codes[-1] + (v or 0))
    # All word boundaries, including the beginning and end of this paragraph.
    at = {v: i for i, v in enumerate(pref)}
    for i in range(n):
        if i + 4 <= n:
            if invalid[i + 4] == invalid[i]:
                d["valued"] += 1
            if pref[i + 4] - pref[i] == 12:
                d["twelve"] += 1
                if invalid[i + 4] == invalid[i] and codes[i + 4] - codes[i] == 561:
                    d["sum"] += 1
                    st = "".join(words[i : i + 4])
                    if len(set(st)) == 12:
                        d["unique"] += 1
                        sig = t.signature(st)
                        need = sorted(set(t.LETTERS) - set(st))
                        surplus = sorted(set(st) - set(t.LETTERS))
                        if sig in t.SETS:
                            d["full"] += 1
                        short.append(
                            dict(
                                mode=mode,
                                pin=k,
                                p=p,
                                first=i + 1,
                                retained=12 - len(need),
                                missing="".join(need),
                                extra="".join(surplus),
                            )
                        )
            if words[i] in ("علي", "علم", "صراط", "طه"):
                code = TARGETS.get(tuple(words[i : i + 4]))
                if code:
                    exact.append(dict(mode=mode, pin=k, p=p, first=i + 1, key=code))
        for width in (12, 14):
            j = at.get(pref[i] + width)
            if j is None or invalid[j] != invalid[i]:
                continue
            d["runs_" + str(width)] += 1
            if codes[j] - codes[i] not in ((561,) if width == 12 else (575, 693)):
                continue
            seq = words[i:j]
            name = t.SETS.get(t.signature("".join(seq)))
            if name is None:
                continue
            hits.append(
                dict(
                    mode=mode,
                    pin=k,
                    p=p,
                    first=i + 1,
                    last=j,
                    words=j - i,
                    inventory=name,
                    exact=TARGETS.get(tuple(seq), ""),
                    reading=" ".join(seq),
                )
            )
            d[name + "_all"] += 1
            d[name + "_four"] += int(j - i == 4)


def analyze(group, k, p, w, counts, exacts, hits, short):
    cooked_words = [cooked(x) for x in w]
    for i, mode in enumerate(("base", "diagnostic")):
        # If dropping an isolated hamza would empty a complete word, keep it
        # as an opaque marker so it cannot silently join the two sides.
        words = [a[i] or "?" for a in cooked_words]
        vals = [a[i + 2] if a[i] else None for a in cooked_words]
        consider(mode, k, p, words, vals, counts[group, mode], exacts, hits, short)


def main(base, school, qfile, out):
    out.mkdir(exist_ok=True, parents=True)
    counts = defaultdict(Counter)
    exacts = []
    hits = []
    short = []
    for group, k, p, w in rows(base, school, qfile):
        analyze(group, k, p, w, counts, exacts, hits, short)
    fields = "all valued twelve sum unique full runs_12 twelve_all runs_14 initials_all initials_four fourteen_all fourteen_four".split()
    totals = [
        dict(section=g, mode=m, **{f: d[f] for f in fields})
        for (g, m), d in sorted(counts.items())
    ]
    for name, data in (
        ("screen", totals),
        ("exact", exacts),
        ("matches", hits),
        ("differences", short),
    ):
        t.c.write(out / (name + ".csv"), data)
    print(
        "Instances",
        len(hits),
        "exact",
        len(exacts),
        "four-word comparisons",
        len(short),
    )
    return totals, exacts, hits, short


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), t.HERE)
