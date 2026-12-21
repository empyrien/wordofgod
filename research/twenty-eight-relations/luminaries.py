"""Closed reading test for light/luminary/line/secret. See luminaries-plan.md.

Dual-looking controls include plurals. Test exact article-bearing sets first,
then allow bare counterparts found in the same chapter collection. Keep "in"
and every other word in the position counts. No scrambling.
"""

from collections import Counter, defaultdict
from itertools import chain, combinations, groupby
import sys

from names import inputs, panel, write, dump
from lines import forms, DEF, screen
from orientation import VALUE, sum_letters
from words import pi_parts, afnan
from sources import Work

ROOTS = dict(zip("ABCDc", "نير نور سر سطر سر".split()))
LEX = {}
for tag, root in ROOTS.items():
    for end in ["", "ا"] if tag == "c" else ["ين", "ان"]:
        for tok, art in forms(root + end):
            LEX[tok] = tag, "ال" + root + end, art
LABELS = {
    tok: typ
    for typ, end in [("first", "اولين"), ("other", "اخرين"), ("first", "اولان"), ("other", "اخران")]
    for tok, _ in forms(end)
}
TARGET = ("النيرين", "النورين", "السرين", "السطرين")
ENDS = {"الاولين", "الاخرين"}


def refs(x, idx):
    return x.refs(idx)


def after(x, i):
    if i + 1 < len(x.w) and x.at[i + 1][0] == x.at[i][0]:
        return LABELS.get(x.w[i + 1], "")
    return ""


def collect(x, pool, score, raws, blocks, pairs):
    w = x.w
    d = score[pool]
    d["works"] += 1
    token = {i: LEX[t] for i, t in enumerate(w) if t in LEX}
    for i, (tag, norm, art) in token.items():
        d[tag] += 1
        nxt = after(x, i)
        if nxt:
            d[tag + "_" + nxt] += 1
        raws.append(
            (
                pool,
                x.key,
                x.loc(i),
                tag,
                w[i],
                int(art),
                norm,
                sum_letters(w[i]),
                sum_letters(norm),
                nxt,
                screen(i, w) if tag in "ABD" else "",
            )
        )
    for method in ("dual", "relax_secret"):
        loc = [i for i, v in token.items() if v[0] != "c" or method != "dual"]

        def seq(ids):
            return "".join(token[i][0] for i in ids)

        # Strict projection on each of the four forms. For fallback triples also
        # inspect projections on subsets, allowing no duplicate of a subset term.
        for k in [4, 3]:
            for cols in combinations("ABCD", k):
                ids = [i for i in loc if token[i][0].upper() in cols]
                for h in range(len(ids) - k + 1):
                    idx = ids[h : h + k]
                    q = seq(idx)
                    if len(set(q.upper())) < k or idx[-1] - idx[0] > 150:
                        continue
                    span = idx[-1] - idx[0]
                    first, last = idx[0], idx[-1]
                    same = int(x.at[first][0] == x.at[last][0])
                    inside = [i for i in loc if first <= i <= last]
                    whole = [i for i in loc if x.at[i][0] == x.at[first][0]] if same else []
                    lab = next((after(x, i) for i in idx if token[i][0] == "D"), "")
                    blocks.append(
                        (
                            pool,
                            x.key,
                            method,
                            k,
                            q,
                            span,
                            same,
                            refs(x, idx),
                            seq(inside),
                            seq(whole),
                            lab,
                            " ".join(w[i] for i in idx),
                            " ".join(str(sum_letters(w[i])) for i in idx),
                            " ".join(str(sum_letters(token[i][1])) for i in idx),
                        )
                    )
                    if same and span <= 40:
                        d[method + "_" + str(k)] += 1
                        if lab:
                            d[method + "_" + str(k) + "_with_marker"] += 1
    ab = [i for i, t in token.items() if t[0] in "AB"]
    for h, i in enumerate(ab):
        for j in ab[h + 1 :]:
            if j - i > 150:
                break
            if token[i][0] == token[j][0]:
                continue
            q = token[i][0] + token[j][0]
            same = x.at[i][0] == x.at[j][0]
            if same and j - i <= 40:
                d[q] += 1
            close = [
                z for z in token if max(j, z) - min(i, z) <= 40 and x.at[z][0] == x.at[i][0] and same
            ]
            # Any D in the 40-token interval with that adjective. Report this
            # weaker test separately from the order of the full four forms.
            ds = [after(x, z) for z in close if token[z][0] == "D"]
            match = ("first" if q == "AB" else "other") in ds
            if match:
                d[q + "_with_line_marker"] += 1
            pairs.append(
                (
                    pool,
                    x.key,
                    refs(x, [i, j]),
                    q,
                    j - i,
                    int(same),
                    after(x, i),
                    after(x, j),
                    seq(close),
                    refs(x, close),
                    " ".join(f"{x.loc(z)}={after(x, z)}" for z in close if token[z][0] == "D"),
                    int(match),
                )
            )


def study(corpus, transcript):
    scores = defaultdict(Counter)
    raws, blocks, pairs = [], [], []
    chapters = defaultdict(list)
    for x in chain(corpus, afnan(transcript)):
        if x.key == "BB00002":
            for key, a, b in pi_parts(x):
                y = Work(key, x.w[a:b], x.at[a:b])
                collect(y, "PI", scores, raws, blocks, pairs)
                chapters["PI"].append(y)
        else:
            p = panel(x)
            collect(x, p, scores, raws, blocks, pairs)
            if p == "QA":
                chapters[p].append(x)
    write(
        "luminary-words.csv.gz",
        "panel id at role token article norm written_value norm_value following cues150",
        raws,
    )
    write(
        "luminary-blocks.csv",
        "panel id method k order span same positions between full_unit following_D words actual norm",
        blocks,
    )
    write(
        "luminary-pairs.csv",
        "panel id positions order span same following_A_or_B following_B_or_A near40 near_positions D_markers expected_D",
        pairs,
    )
    dump(
        "luminaries.json",
        dict(
            counts=scores,
            words={w: sum_letters(w) for w in TARGET + ("سرين", "السر", "سر", "النييرين", "السررين")},
        ),
    )
    controls(chapters)


def four_in(row):
    """All consecutive projections on four distinct terms in a 40-position span."""
    for h, (pos, word) in enumerate(row):
        for rest in combinations([p for p in row[h + 1 :] if p[0] - pos <= 40], 3):
            idx, terms = zip(*(((pos, word),) + rest))
            if len(set(terms)) < 4:
                continue
            # Reject ANY omitted instance of a selected term within these boundaries.
            if sum(i <= idx[-1] and w in terms for i, w in row[h:]) == 4:
                yield terms, idx


def controls(groups):
    out, shared, inventory = [], [], []
    metrics = {}
    for pool, chapters in groups.items():
        assert len(chapters) == 111
        canon = {"ال" + m[1] for x in chapters for w in x.w if (m := DEF.fullmatch(w))}
        for mode in ("definite", "plus_bare"):
            # Unambiguous bare forms only. Retain article-bearing hits by priority.
            alt = defaultdict(set)
            if mode == "plus_bare":
                for full in canon:
                    for w, art in forms(full[2:]):
                        if not art:
                            alt[w].add(full)
            lookup = {w: next(iter(a)) for w, a in alt.items() if len(a) == 1}
            index = defaultdict(list)
            for x in chapters:
                for para, u in groupby(range(len(x.w)), key=lambda i: x.at[i][0]):
                    found = []
                    for i in u:
                        w = x.w[i]
                        m = DEF.fullmatch(w)
                        v = "ال" + m[1] if m else lookup.get(w)
                        if v:
                            found.append((i, v))
                    if not found:
                        continue
                    for terms, idx in four_in(found):
                        index[terms].append((x.key, str(para), x.refs(idx)))
                    if x.key[-3:] in ("101", "108") and (
                        (pool == "PI" and str(para) in {"2590", "2804"})
                        or (pool == "QA" and str(para).startswith("42p"))
                    ):
                        for i, v in found:
                            inventory.append(
                                (pool, mode, x.key, str(para), x.loc(i), x.w[i], v, int(v in TARGET))
                            )
            for terms, locs in index.items():
                counterpart = index.get(terms[::-1], [])
                if not counterpart:
                    continue
                ok = all(set(t) <= set(VALUE) for t in terms)
                totals = [sum_letters(t) for t in terms] if ok else []
                eq = int(len(set(totals)) < 4) if ok else -1
                for a, ap, ai in locs:
                    for b, bp, bi in counterpart:
                        if a >= b:
                            continue
                        same = int(ap.split("p")[0] == bp.split("p")[0]) if pool == "QA" else -1
                        out.append(
                            (
                                pool,
                                mode,
                                a,
                                ap,
                                ai,
                                b,
                                bp,
                                bi,
                                " ".join(terms),
                                int(bool(ENDS.intersection(terms))),
                                eq,
                                " ".join(map(str, totals)),
                                same,
                                int(set(terms) == set(TARGET)),
                            )
                        )
            for keep in ("all", "no_end_adjectives"):
                rows = [
                    z for z in out if z[0] == pool and z[1] == mode and (keep == "all" or not z[9])
                ]

                def stats(rows):
                    def sets(rows):
                        return len({frozenset(row[8].split()) for row in rows})

                    return dict(
                        instances=len(rows),
                        sets=sets(rows),
                        pairs=len({(r[2], r[5]) for r in rows}),
                        with_equal=sets([r for r in rows if r[10] == 1]),
                        unknown=sets([r for r in rows if r[10] == -1]),
                        same_unit=sets([r for r in rows if r[12] == 1]) if pool == "QA" else None,
                        target=sum(r[-1] for r in rows),
                    )

                metrics[f"{pool}_{mode}_{keep}"] = dict(
                    all=stats(rows),
                    focal=stats([r for r in rows if r[2].endswith("101") and r[5].endswith("108")]),
                )
            for locs in index.values():
                for key, pid, _ in locs:
                    shared.append((pool, mode, key, pid))
    write(
        "luminary-swaps.csv",
        "panel method first unit1 positions1 last unit2 positions2 terms endpoints equal sums same_unit target",
        out,
    )
    write(
        "luminary-candidates.csv",
        "panel method id at count",
        [(*k, n) for k, n in Counter(shared).items()],
    )
    write("luminary-inventory.csv", "panel method id unit at token norm focal", inventory)
    dump("luminary-controls.json", metrics)


if __name__ == "__main__":
    study(inputs(sys.argv[1:-1]), sys.argv[-1])
