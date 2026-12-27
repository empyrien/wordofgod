"""Test the two letter limits on complete chapters and consecutive ranges.
python3 -B research/formula-readings/highest.py QURAN_JSON SIMPLE_CLEAN OUT
Only locations and counts are exported. All positions count from 1 within a chapter.
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

from moon import LET, value
from moon_limits import source
from numeral_advice import write

# Common full spellings for a sensitivity check, with final hamza where shown.
NAMES = "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
assert len(LET) == len(NAMES) == 28 and all(c == label[0] for c, label in zip(LET, NAMES))
FOLD = str.maketrans("أإآٱؤئءىة", "ااااويايه")
NAMED = {c: value(x) for c, x in zip(LET, NAMES)}


def letters(w):
    t = "".join(w).translate(FOLD)
    assert set(t) <= set(LET)
    return t


def limit(w):
    return max((value(c) for c in letters(w)), default=0)


SPECS = "all up_to_qaf qaf_max qaf_once say_qaf say_qaf_up_to_sad say_qaf_sad sum_1002 sum_1002_qaf sum_1002_both".split()


def traits(say, hi, tail, one, total):
    cap = hi <= 100
    qaf = hi == 100
    both = qaf and say and tail == 90
    return (
        True,
        cap,
        qaf,
        qaf and one,
        qaf and say,
        qaf and say and tail <= 90,
        both,
        total == 1002,
        total == 1002 and qaf,
        total == 1002 and both,
    )


def run(j, t, out):
    out.mkdir(exist_ok=True, parents=True)
    chapters = []
    limits = []
    results = []
    special = []
    byword = []
    number = []
    for key, data in source(j, t).items():
        inv = data[1, 1]
        sets = defaultdict(list)
        for (s, n), tokens in sorted(data.items()):
            assert len(sets[s]) + 1 == n
            sets[s].append(tokens)
        counts = defaultdict(Counter)
        cases = defaultdict(set)
        maxima = Counter()
        starts = Counter()
        for s, vs in sets.items():
            words = [w for ls in vs for w in ls]
            st = list(accumulate(map(len, vs), initial=0))
            a = letters(words)
            assert value(a) == sum(value(w) for w in words)
            n = len(words)
            assert n == st[-1]
            mx = [limit([w]) for w in words]
            q = [letters([w]).count("ق") for w in words]
            sums = list(accumulate(map(value, words), initial=0))
            qs = list(accumulate(q, initial=0))
            assert all(x < y for x, y in zip(sums, sums[1:]))
            h = max(mx)
            maxima[h] += 1
            comma = words[0] == "قل"
            if comma:
                starts[h] += 1
            add = list(inv) if s not in (1, 9) else []
            nh = max(NAMED[c] for c in a)
            top = LET.index(next(c for c in LET if value(c) == h)) + 1
            chapters.append(
                [
                    key,
                    s,
                    n,
                    len(a),
                    sums[n],
                    h,
                    top,
                    a.count(LET[top - 1]),
                    int(comma),
                    max(mx[1:]),
                    a.count("ق"),
                    a.count("ص"),
                    limit(add + words),
                    nh,
                    max(NAMED[c] for c in letters(words[1:])),
                ]
            )
            if s == 112:
                for z in range(n):
                    byword.append(
                        [
                            key,
                            z + 1,
                            bisect_right(st, z),
                            sums[z + 1] - sums[z],
                            sums[z + 1],
                            mx[z],
                            q[z],
                            letters([words[z]]).count("ص"),
                        ]
                    )
                for target in ["الله", "احد", "الصمد", "هو"]:
                    positions = [k + 1 for k, w in enumerate(words) if letters([w]) == target]
                    assert positions
                    number.append(
                        [
                            key,
                            target,
                            " ".join(map(str, positions)),
                            value(target),
                            limit([target]),
                            max(NAMED[c] for c in target),
                        ]
                    )

            def note(i, k, hi, tail, scope):
                one = qs[k] - qs[i] == 1
                z = sums[k] - sums[i]
                flags = traits(words[i] == "قل", hi, tail, one, z)
                for name, flag in zip(SPECS, flags):
                    if not flag:
                        continue
                    for sample in ("any", "begin") if i == 0 else ("any",):
                        counts[scope, sample][name] += 1
                        cases[scope, sample, name].add(s)
                if flags[-4] or flags[-3] or (scope == "verses" and flags[4]):
                    special.append(
                        [
                            key,
                            scope,
                            s,
                            i + 1,
                            k,
                            bisect_right(st, i),
                            bisect_right(st, k - 1),
                            int(words[i] == "قل"),
                            hi,
                            tail,
                            z,
                            qs[k] - qs[i],
                        ]
                    )

            for left, i in enumerate(st[:-1]):
                h = mx[i]
                tail = 0
                stop = i + 1
                for k in st[left + 1 :]:
                    tail = max(tail, max(mx[stop:k], default=0))
                    stop = k
                    note(i, k, max(h, tail), tail, "verses")
            # Strictly positive word values. At most one endpoint per start can give 1002.
            index = {v: i for i, v in enumerate(sums)}
            for i, x in enumerate(sums[:-1]):
                k = index.get(x + 1002)
                if k is None:
                    continue
                note(i, k, max(mx[i:k]), max(mx[i + 1 : k], default=0), "words_at_1002")
        for rank, c in enumerate(LET, 1):
            bound = value(c)
            limits.append(
                [
                    key,
                    rank,
                    c,
                    bound,
                    NAMED[c],
                    maxima[bound],
                    sum(n for v, n in maxima.items() if v <= bound),
                    starts[bound],
                ]
            )
        for (scope, sub), d in sorted(counts.items()):
            for what in SPECS:
                results.append([key, scope, sub, what, d[what], len(cases[scope, sub, what])])
        assert counts["verses", "any"]["all"] == 333667
        print(key, "min / max distribution", sorted(maxima.items()))
        for k, z in sorted(counts.items()):
            print(k, " ".join(str(z[what]) for what in SPECS))
    write(
        out,
        "highest-chapters",
        "edition chapter words letters abjad largest rank times starts_qul after_first qafs sads with_opening spelled spelled_after_first",
        chapters,
    )
    write(
        out,
        "highest-thresholds",
        "edition rank letter level name_value equal no_higher starts_qul_equal",
        limits,
    )
    write(out, "highest-words", "edition word verse value cumulative largest qaf sad", byword)
    write(out, "highest-names", "edition term word_positions total largest spelled", number)
    write(out, "highest-summary", "edition units starts test ranges chapters", results)
    write(
        out,
        "highest-ranges",
        "edition units chapter start end first_verse last_verse starts_qul largest following sum qaf_count",
        special,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
