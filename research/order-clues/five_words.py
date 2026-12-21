"""Alternative words inside the two BH hits. The totals were obtained from an
alignment search. Vocabulary ranks here condition on those totals throughout."""

from collections import defaultdict, Counter
from math import prod
from functools import lru_cache
import sys
from remaining import B, READINGS, blocks
from end361 import hexid
from positions import val
from number_lookup import write
from official_openings import parse
from kawthar import load, groups, calc

A = "المقدس عن كل شيء".split()
C = "قدسناك عن كل شيء".split()
I = "انت".split() + B
M = "كنت".split() + B
TARGET_IDS = ("BH00060", "BH00367")
FAMILY = ("الم", "ناك")


@lru_cache(None)
def digits(t):
    return val(t)


def station(w, route):
    if route == "graphic":
        return val(w)
    if route == "one":
        return val(w.translate(str.maketrans("ئؤ", "ءء")))
    if route == "six":
        return val(w.translate(str.maketrans("ئؤء", "ووو")))
    if route == "ten":
        return val(w.translate(str.maketrans("ئؤء", "ييي")))
    if route == "double":
        # These are observed marks in the specific Arabic passages.
        return val(w) + {"المقدس": 4, "قدسناك": 4, "كل": 30, "باقيا": 10}.get(w, 0)
    raise ValueError(route)


def ranks(c, words):
    return [
        [
            a,
            val(a),
            len(c[val(a)]),
            sum(c[val(a)].values()),
            c[val(a)][a],
            1 + sum(n > c[val(a)][a] for n in c[val(a)].values()) if c[val(a)][a] else None,
            c[val(a)].most_common(5),
        ]
        for a in words
    ]


def init():
    return dict(
        c=defaultdict(Counter),
        prefix=Counter(),
        before=Counter(),
        total=0,
        overlap=Counter(),
        suffixes=Counter(),
        hits=[],
        near=[],
        name_forms=Counter(),
        examples=[],
        root_access=Counter(),
        exact_five=[],
        same_estimate=Counter(),
        word_235=Counter(),
        held_back=defaultdict(Counter),
        phrase_numbers=Counter(),
    )


def look(d, k, r, w, rule):
    c = d["c"]
    core = {451, 470, 114, 76, 50, 311, 235, 120, 126}
    vals = list(map(val, w))
    d["total"] += len(w)
    for j, (x, v) in enumerate(zip(w, vals)):
        if v in core:
            c[v][x] += 1
            if k not in TARGET_IDS:
                d["held_back"][v][x] += 1
        if v == 235:
            d["word_235"][x] += 1
        if x in ("المقدس", "قدسناك"):
            d["root_access"][x] += 1
            if w[j + 1 : j + 2] == ["عن"]:
                d["root_access"][x + " عن"] += 1
            if w[j + 1 : j + 4] == A[1:]:
                d["root_access"][x + " عن كل شيء"] += 1
        if x == "عن":
            d["suffixes"]["an"] += 1
        if x == "كل" and j + 1 < len(w) and w[j + 1] == "شيء":
            d["suffixes"]["all"] += 1
            if j >= 1 and w[j - 1] == "عن":
                d["suffixes"]["apart"] += 1
                if j >= 2:
                    d["prefix"][w[j - 2]] += 1
            if j >= 1 and w[j - 1] == "بعد":
                d["suffixes"]["after"] += 1
                if j >= 2:
                    d["before"][w[j - 2]] += 1
            if j >= 2 and w[j - 2 : j] == B[:2]:
                d["suffixes"]["remaining"] += 1
        if j + 4 <= len(w) and abs(v - 235) <= 5:
            delta = [a - b for a, b in zip(vals[j : j + 4], (235, 120, 50, 311))]
            err = max(map(abs, delta))
            if err <= 5:
                seq = w[j : j + 4]
                d["phrase_numbers"][err] += 1
                if err == 0:
                    d["hits"].append([k, r, j + 1, seq, hexid(seq)])
                else:
                    d["near"].append([k, r, j + 1, seq, delta])
        if (
            j + 5 <= len(w)
            and v in (451, 470)
            and tuple(vals[j + 1 : j + 5]) == (114, 76, 50, 311)
        ):
            d["exact_five"].append([k, r, j + 1, w[j : j + 5]])
        if j + 3 <= len(w) and v == 114 and vals[j + 1] in (120, 126) and vals[j + 2] == 311:
            d["same_estimate"][str(vals[j + 1])] += 1


def tied(c):
    groups = defaultdict(list)
    doubles = []
    for word, n in c.items():
        if val(word) > 0:
            groups[val(word)].append([word, n])
    pairs = []
    for a in sorted(c):
        if len(a) == 6 and a.startswith("الم") and a[3:] + "ناك" in c:
            b = a[3:] + "ناك"
            assert val(a) == val(b)
            pairs.append([a, b, c[a], c[b], val(a)])
    for v, words in groups.items():
        if len(words) > 1:
            doubles.append([v, sorted(words)])
    return dict(
        types=len(c),
        locations=sum(c.values()),
        distinct_values=len(groups),
        most_common=c.most_common(15),
        ties=len(doubles),
        tied_words=sorted(doubles)[:50],
        template=pairs,
        forms1=sum(len(t) == 6 and t.startswith("الم") for t in c),
        forms2=sum(len(t) == 6 and t.endswith("ناك") for t in c),
    )


def finish(d):
    c = d.pop("c")
    subset = d.pop("held_back")
    d["ranks"] = {
        k: ranks(c, w) for k, w in [("predicted", A), ("other", C), ("book", B), ("five", I)]
    }
    d["out_of_work"] = ranks(subset, A)
    d["out_of_work_other"] = ranks(subset, C)
    d["cartesian"] = prod(len(c[val(a)]) for a in A)
    d["candidates"] = dict(apart=tied(d.pop("prefix")), after=tied(d.pop("before")))
    d["all_both"] = tied(d["word_235"])["template"]
    d["word_235"] = d["word_235"].most_common(16)
    return d


def sources(main, uth, full, brl):
    out = {}
    for f, p, lab in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, r = load(f, p, lab)
        w = groups(q)[112]
        m = groups(r)[112]
        interpretations = {}
        for rule in ("written", "all", "lexical"):
            z = [calc(a, b, rule=rule) for a, b in zip(w, m)]
            interpretations[rule] = dict(
                values=z,
                all5=[sum(z[:6]), sum(z[6:8]), z[8], z[9], sum(z[10:])],
                BH=[sum(z[5:7]), sum(z[7:9]), z[9], sum(z[10:])],
            )
        out[lab] = interpretations
    out["official"] = []
    for ids, pars in parse(brl):
        for i, words in enumerate(pars, 1):
            for j in range(len(words) - 3):
                take = list(words[j : j + 4])
                if take in (A, C):
                    out["official"].append([ids[0], i, j + 1, take])
    return out


def rules():
    q = "قائم"
    qa = "قايم"
    y = "قيوم"
    b = "بهاء"
    return {
        "name_14_5_9": [val(y) - station(q, "one"), val(y) - val(qa), val(y) - station(q, "six")],
        "baha": [station(b, "six"), val("ه"), val(b)],
        "stem": {s: val(s) for s in ("قدس", "الم", "ناك")},
        "words": {
            rule: {
                tag: [station(s, rule) for s in w]
                for tag, w in [("A", A), ("C", C), ("I", I), ("M", M)]
            }
            for rule in ("one", "six", "ten", "graphic", "double")
        },
    }


def run(main, uth, full, cache, more, it, brl):
    out = {
        "method": "Exact contiguous target words in a single paragraph. Ranks give [word, value, types, tokens, observed word count, 1-based frequency rank (null for missing), five common choices]. Held-out excludes BH00060 and BH00367 wholly. Out-of-author frequencies use their own corpus. Cartesian product counts all theoretical combinations ignoring language and spacing. Tied words use exact written letter sums with no lemmatization. The alif lam mim and nun alif kaf patterns require six letters. Graphic uses ordinary published conventions. One, six, ten set every independent hamza or seat to that value. Double is a local stress test of the specified marks, not a restoration of unpointed texts.",
        "sensitivity": rules(),
        "verification": sources(main, uth, full, brl),
    }
    for rule in READINGS:
        corp = defaultdict(init)
        for k, r, w in blocks((cache, more, it), rule):
            look(corp[k[:2]], k, r, w, rule)
        out[rule] = {k: finish(z) for k, z in corp.items()}
        print(
            rule,
            {
                k: (
                    len(d["hits"]),
                    len(d["near"]),
                    d["suffixes"]["apart"],
                    d["candidates"]["apart"]["template"],
                )
                for k, d in out[rule].items()
            },
        )
    return out


if __name__ == "__main__":
    write(run(*sys.argv[1:8]), sys.argv[8])
