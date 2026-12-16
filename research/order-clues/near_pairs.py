"""Local-letter plan sections 1, 2 and 4. Original order, same paragraph."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from random import Random
import sys
from number_lookup import write
from tha_windows import SEED, NAMES, values, family
from verbs import rows

FRUIT = {(w,) for w in "الثمر الثمرة الثمره ثمر ثمرة ثمره".split()}
POINT = {
    tuple(x.split()) for x in ("النقطة الاولي", "النقطه الاولي", "نقطة البيان", "نقطه البيان")
}
DIRECT = {("الثاء",), ("ث",)}
EDGES = (1, 2, 4)
MODES = ("exact", "name_wildcard", "name_absent", "other_name")
ARABIC = ("بايات", "الحزن")
THA = "الثاء"
TARGET = 500


@lru_cache(maxsize=250000)
def canon(w):
    return "".join(sorted(c for c in w if c not in "اء"))


FIRST = canon(ARABIC[0])
SECOND = canon(ARABIC[1])
assert (FIRST, SECOND) == tuple(map(canon, ("بيت", "الاحزان")))


def locations(words):
    for j, token in enumerate(words):
        if token in ("ث", "الثاء"):
            yield "letter", j, j + 1, token
        for n, kind, lex in ((1, "fruit", FRUIT), (2, "point", POINT)):
            block = words[j : j + n]
            if block in lex or (token.startswith("و") and (token[1:],) + block[1:] in lex):
                yield kind, j, j + n, " ".join(block)


def gap(i, j, k):
    # Offset one means immediately adjacent. A cue must fit wholly outside.
    if k <= i:
        return -(i - k + 1)
    if j >= i + 2:
        return j - i - 1
    return None


def match_left(w, i, left, mode):
    n = len(left)
    if mode == "name_absent":
        return i >= n - 1 and w[i - (n - 1) : i] == left[:-1]
    if i < n or w[i - n : i - 1] != left[:-1]:
        return False
    last = w[i - 1]
    return mode == "name_wildcard" or (
        last == THA if mode == "exact" else last in NAMES and last != THA
    )


def local_test():
    assert tuple(locations(("الثاء", "والثمرة", "ونقطة", "البيان", "وث", "ث"))) == (
        ("letter", 0, 1, "الثاء"),
        ("fruit", 1, 2, "والثمرة"),
        ("point", 2, 4, "ونقطة البيان"),
        ("letter", 5, 6, "ث"),
    )
    assert match_left(("حمامة", "الثاء", "بايات"), 2, ("حمامة", THA), "exact")
    assert match_left(("حمامة", "بايات"), 1, ("حمامة", THA), "name_absent")
    assert not match_left(("حمامة", "بايات"), 1, ("حمامة", THA), "name_wildcard")
    rng = Random(533)
    for _ in range(1000):
        i = rng.randint(0, 39)
        j = rng.randint(0, 39)
        k = j + rng.choice((1, 2))
        oracle = (
            None
            if {i, i + 1}.intersection(range(j, k))
            else min((b - a for a in (i, i + 1) for b in range(j, k)), key=abs)
        )
        assert gap(i, j, k) == oracle
    return 1000


def run(paths):
    checks = local_test()
    seed = next(w for _, k, n, w in rows(*paths) if k == SEED and n == 22)
    assert seed[141:144] == (THA,) + ARABIC
    left = seed[138:142]
    right = seed[144:148]
    csum = defaultdict(Counter)
    families = defaultdict(set)
    seen = Counter()
    compare = defaultdict(Counter)
    comp_families = defaultdict(set)
    cues = []
    alternatives = []
    matched = []
    other = []
    totals = Counter()

    def tick(stream, fam, label):
        for by in (stream, "all"):
            csum[by][label] += 1
            families[by, label].add(fam)

    for _, k, n, w in rows(*paths):
        fam = family(k)
        outside = fam != family(SEED)
        stream = k[:2]
        marks = None
        for i in range(len(w) - 1):
            u, v = w[i], w[i + 1]
            a, b = values(u)[0], values(v)[0]
            if min(a, b) < 1:
                continue
            sc = a + b - len(u) - len(v)
            pair = (u, v)
            if outside:
                tick(stream, fam, "eligible")
            if sc == TARGET:
                p = dict(pin=k, family=fam, paragraph=n, first=i + 1, words=pair, adjusted=sc)
                if k == SEED or (canon(u) == FIRST and canon(v) == SECOND):
                    before = i >= 1 and w[i - 1] == THA
                    pairbefore = i >= 2 and w[i - 2 : i] == ("حمامة", THA)
                    after = (
                        i + 4 <= len(w)
                        and w[i + 2] == "قد"
                        and w[i + 3].startswith("است")
                        and len(w[i + 3]) == 6
                    )
                    alternatives.append(
                        dict(
                            **p,
                            name_before=before,
                            dove_before=pairbefore,
                            predicate_after=after,
                            observed_previous=w[i - 1] if i else None,
                            observed_next=w[i + 2] if i + 2 < len(w) else None,
                        )
                    )
                if outside:
                    if marks is None:
                        marks = list(locations(w))
                    tick(stream, fam, "adjusted_500")
                    choices = defaultdict(list)
                    for kind, j, end, phrase in marks:
                        distance = gap(i, j, end)
                        if distance is not None:
                            choices[kind].append(
                                dict(term=phrase, first=j + 1, nearest_distance=distance)
                            )
                    for kind, group in choices.items():
                        group.sort(key=lambda t: (abs(t["nearest_distance"]), t["first"]))
                        tick(stream, fam, kind)
                        if abs(group[0]["nearest_distance"]) <= 19:
                            tick(stream, fam, kind + "_19")
                    if choices:
                        cues.append(dict(**p, cues=dict(choices)))
            if i + 2 >= len(w) or w[i + 2] != right[0]:
                continue
            for nr in EDGES:
                if w[i + 2 : i + 2 + nr] != right[:nr]:
                    continue
                for nl, mode in product(EDGES, MODES):
                    if not match_left(w, i, left[-nl:], mode):
                        continue
                    lens = len(u) == len(v) == 5
                    form = u.startswith("ب") and v.startswith("ال")
                    hit = sc == TARGET
                    for scope in ("outside",) if outside else ("seed_family",):
                        key = (scope, nl, nr, mode)
                        for tag, good in [
                            ("all", True),
                            ("adjusted_500", hit),
                            ("five_each", lens),
                            ("prefixes", form),
                            ("both_forms", lens and form),
                            ("value_both_forms", hit and lens and form),
                            ("value_lengths", hit and lens),
                            ("value_prefixes", hit and form),
                        ]:
                            if not good:
                                continue
                            compare[key][tag] += 1
                            comp_families[key, tag].add(fam)
                        if mode in ("exact", "other_name") and nr >= 2:
                            matched.append(
                                dict(
                                    pin=k,
                                    paragraph=n,
                                    first=i + 1,
                                    left=nl,
                                    right=nr,
                                    mode=mode,
                                    value=sc,
                                )
                            )
                        if hit and lens and form and outside:
                            loc = (k, n, i + 1)
                            if not seen[loc]:
                                other.append(dict(pin=k, paragraph=n, first=i + 1, words=pair))
                            seen[loc] += 1
                        totals[scope] += 1

    def asdict(scope, lo, hi, mode):
        key = (scope, lo, hi, mode)
        tags = (
            "all",
            "adjusted_500",
            "five_each",
            "prefixes",
            "both_forms",
            "value_both_forms",
            "value_lengths",
            "value_prefixes",
        )
        return dict(
            scope=scope,
            left=lo,
            right=hi,
            mode=mode,
            occurrences={t: compare[key][t] for t in tags},
            families={t: len(comp_families[key, t]) for t in tags},
        )

    assert sum(r["pin"] == SEED for r in alternatives) == 2
    assert compare[("seed_family", 4, 4, "exact")]["value_both_forms"] >= 1
    return dict(
        checks=checks,
        left=left,
        right=right,
        alternatives=alternatives,
        counts={
            s: dict(occurrences=dict(csum[s]), families={t: len(families[s, t]) for t in csum[s]})
            for s in ("BB", "BH", "AB", "IT", "all")
        },
        proximity=cues,
        flanks=[asdict(*x) for x in product(("seed_family", "outside"), EDGES, EDGES, MODES)],
        close_flanks=matched,
        outside_all_conditions=other,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
