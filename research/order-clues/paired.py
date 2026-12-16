"""Overlapping traditions and the single unambiguous external numerical match."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import product
import re, sys
from number_words import raw_digits, all_original, both, H
from stage import normalize
from positions import val
from circle_text import quran, joined, conjunctions, BASMALA
from boundaries import works, source, find, bare
from number_lookup import write
from functools import lru_cache

C1 = "حسبنا الله ونعم الوكيل"
C2 = "نعم المولي ونعم النصير"
C3 = "وترزق من تشاء بغير حساب"
COMP = "بميزان وحساب علي قدر معلوم رزقي معين"


def number_pattern():
    two = "(?:ا?لف[اي]ن|دوهزار|اثنيالف|الفان)"
    eight = "(?:ثمان[يي]?[ةاه]?" + H + "|هشتصد|هشصد)"
    rest = "(?:" + both("ثمان[يي]?[ةاه]?", "ثمان[يو]ن") + "|هشتادو?هشت)"
    return re.compile(
        "(?:" + both(two, both(eight, rest)) + "|" + both(both(two, eight), rest) + ")"
    )


def check_numeric(folder):
    pat = number_pattern()
    for s in [
        "الفان وثمانمائة وثمانية وثمانون",
        "ثمان و ثمانين و ثمان مائه و الفين",
        "دو هزار و هشتصد و هشتاد و هشت",
    ]:
        assert pat.fullmatch(joined(normalize(s))), s
    mentions = []
    same = []
    hits = []
    for k, i, raw in all_original(folder):
        if re.search(r"\d", raw) and 2788 in raw_digits(raw):
            mentions.append([k, i, "figure"])
        if "ثمان" in raw or "هشت" in raw or "الف" in raw or "هزار" in raw or "لف" in raw:
            if pat.search(joined(normalize(raw))):
                mentions.append([k, i, "words"])
        if k == "BH02611":
            t = conjunctions(normalize(raw))
            w = t.split()
            hits.extend([i, j + 1] for j, s in enumerate(w) if val(s) == 2788)
            if i == 4:
                assert COMP in t and C3 in t
                same = [len(joined(COMP)), val(joined(COMP))]
    return dict(number_candidates=mentions, BH02611_matching_words=hits, contrast=same)


def run(paths, proof):
    folder, cache, commentary, simple, other = paths
    q = quran(simple, "simple")
    idx = source(q)
    by3 = defaultdict(list)
    for r, v in q.items():
        if r.split(".")[0] != "1" and r.endswith(".1") and v[:4] == BASMALA.split():
            v = v[4:]
        ch, num = map(int, r.split("."))
        w = tuple(v)
        for i in range(len(w) - 2):
            by3[bare(w[i : i + 3])].append((ch, num, w, i))

    @lru_cache(None)
    def references(x):
        return {
            (c, j, i == 0, i + len(x) == len(w))
            for c, j, w, i in by3[bare(x[:3])]
            if bare(w[i : i + len(x)]) == bare(x)
        }

    def near(x, y):
        return any(
            a[0] == b[0] and a[1] + 1 == b[1] and a[3] and b[2]
            for a, b in product(references(x), references(y))
        )

    formulas = defaultdict(list)
    f1 = joined(C1)
    f2 = joined(C2)
    counts = defaultdict(Counter)
    pairs = defaultdict(lambda: defaultdict(list))
    for k, i, t in works(cache, commentary, other):
        a = k[:2]
        z = conjunctions(t)
        together = joined(z)
        for s, phrase in [
            ("first", f1),
            ("second", f2),
            ("contact", f1 + f2),
            ("with_waw", f1 + "و" + f2),
            ("2788", joined(C3)),
        ]:
            if phrase in together:
                formulas[s].append([k, i, together.count(phrase)])
                if proof:
                    j = together.index(phrase)
                    print(s, k, i, together[max(0, j - 22) : j + len(phrase) + 22], file=proof)
        w = z.split()
        seq = find(w, idx)
        lookup = {row[0]: row[1] for row in seq}
        for pos, x, only, overlap in seq:
            y = lookup.get(pos + len(x))
            if not y:
                continue
            m, n = map(lambda x: len("".join(x)), (x, y))
            if not (16 <= m <= 22 and 16 <= n <= 22):
                continue
            prev = [s for j, s in lookup.items() if j + len(s) == pos]
            after = lookup.get(pos + len(x) + len(y), ())
            contiguous = near(x, y)
            vals = [len("".join(s)) for s in prev], len("".join(after))
            counts[a][str(m) + "+" + str(n)] += 1
            if m == n == 19 and proof:
                print(
                    "pair",
                    k,
                    i,
                    pos + 1,
                    " | ".join((" ".join(x), " ".join(y))),
                    contiguous,
                    vals,
                    file=proof,
                )
            pairs[a][x, y].append([k, i, pos + 1, contiguous, *vals])

    def summarize(a, keep):
        unique = {xy: r for xy, r in pairs[a].items() if (keep or not r[0][3])}
        scores = Counter((len("".join(x)), len("".join(y))) for x, y in unique)
        both = {xy for xy in unique if all(len("".join(t)) == 19 for t in xy)}
        return dict(
            unique=len(unique),
            hits=sum(len(v) for v in unique.values()),
            u19=scores[19, 19],
            all19=sorted(item for xy in both for item in unique[xy]),
            histogram={str(i) + "+" + str(j): n for (i, j), n in sorted(scores.items())},
        )

    shared = set(pairs["BB"]) & set(pairs["BH"])
    return dict(
        totals=[val(joined(t)) for t in (C1, C2, C3)],
        numeric=check_numeric(Path(folder)),
        formulas=formulas,
        all={a: summarize(a, True) for a in sorted(pairs)},
        excluding_consecutive={a: summarize(a, False) for a in sorted(pairs)},
        shared=sorted(
            [pairs["BB"][xy][0], pairs["BH"][xy][0], [len("".join(t)) for t in xy]]
            for xy in shared
        ),
    )


if __name__ == "__main__":
    proof = open(sys.argv[7], "w", encoding="utf8") if len(sys.argv) > 7 else None
    write(run(sys.argv[1:6], proof), sys.argv[6])
    if proof:
        proof.close()
