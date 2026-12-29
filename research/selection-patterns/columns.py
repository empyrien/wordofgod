"""Reverse a numbered row and column into a single required middle count."""

from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

from audit_positions import ALPHABET
from blind import results, string
from edits import orbit, pairs
from extend import follow, select
from patterns import LABELS, small
from sample_texts import firsts, paras, records, table, vocab, write


def amount(form):
    if any(c not in ALPHABET for c in form):
        return 0
    return sum(small(ALPHABET[c]) for c in form)


def step(m):
    if m <= 0:
        return (0, 0)
    row, col = divmod(m - 1, 9)
    return col + 1, row + 1


def reverse(p):
    assert all(1 <= g <= 9 and w > 0 for g, w in p)
    return tuple(9 * (w - 1) + g for g, w in p)


def columns(raw):
    forms, v = vocab(raw)
    answer = {i: amount(s) for i, s in forms.items()}
    for i, m in answer.items():
        col, row = step(m)
        assert col == small(v[i]) and row <= len(forms[i])
        if m:
            assert sum(ALPHABET[c] for c in forms[i]) == v[i]
            assert reverse([(col, row)]) == (m,)
        else:
            assert v[i] <= 0
    return answer, forms


def index(raw, wanted):
    amounts, forms = columns(raw)
    size = {i: len(f) for i, f in forms.items()}
    first = firsts(raw, "BB")
    counts = defaultdict(Counter)
    both = defaultdict(Counter)
    addresses = []
    lengths = sorted({len(x) for x in wanted} | {3, 5})
    for pin, fam, _, ends, w in records(raw, ("BB",)):
        if pin not in first:
            continue
        for j, off, part in paras(ends, w):
            seq = tuple(amounts[t] for t in part)
            for k in lengths:
                for i in range(len(seq) - k + 1):
                    fragment = seq[i : i + k]
                    if 0 in fragment:
                        continue
                    if k not in (3, 5) and fragment not in wanted:
                        continue
                    counts[k][fragment] += 1
                    # Same column by construction. The width must agree word by word.
                    agree = all((n + 8) // 9 == size[part[i + b]] for b, n in enumerate(fragment))
                    if agree:
                        both[k][fragment] += 1
                    if fragment in wanted:
                        addresses.append(
                            [
                                wanted[fragment],
                                string(fragment),
                                pin,
                                fam,
                                j,
                                i + 1,
                                off + i + 1,
                                int(agree),
                            ]
                        )
    return counts, both, addresses


def search(raw, out):
    trials = [row for stage in (*LABELS, "five") for row in table(out, stage + "-choices")]
    old = table(out, "earlier")
    want = {reverse(pairs(s)): s for r in trials for f in ("edit", "comparison") if (s := r[f])}
    want.update({reverse(pairs(r["pattern"])): r["pattern"] for r in old if int(r["feasible"])})
    counts, both, sites = index(raw, want)
    write(
        out,
        "column-sources",
        "pattern middle pin family paragraph in_paragraph first same",
        sorted(sites),
    )
    earlier = []
    for r in old:
        spec = pairs(r["pattern"])
        code = reverse(spec) if int(r["feasible"]) else ()
        earlier.append(
            [
                r["item"],
                r["arm"],
                r["pattern"],
                r["feasible"],
                string(code),
                counts[len(code)][code],
                both[len(code)][code],
            ]
        )
    write(out, "column-earlier", "item arm pattern feasible middle hits same", earlier)
    matches = []
    for r in trials:
        primary = pairs(r["edit"])
        key = reverse(primary)
        k = len(key)
        other = reverse(pairs(r["comparison"]))
        options = [reverse(x) for x in orbit(primary) if x != primary]
        covered = sum(x in counts[k] for x in options)
        matching = sum(x in both[k] for x in options)
        matches.append(
            [
                r["target"],
                r["item"],
                k,
                r["edit"],
                string(key),
                counts[k][key],
                both[k][key],
                r["comparison"],
                counts[k][other] if other else "",
                both[k][other] if other else "",
                len(options),
                covered,
                matching,
            ]
        )
    write(
        out,
        "column-matches",
        "target item k edit middle hits same comparison other_hits other_same n covered overlap",
        matches,
    )
    print(
        "Hits by length",
        Counter(r[2] for r in matches if r[5]),
        "both",
        sum(r[6] > 0 for r in matches),
    )


def inventory(out):
    return table(out, "targets") + table(out, "five-targets")


def choose(out):
    grade = {z: v for label in (*LABELS, "five") for z, v in results(out, label).items()}
    matches = table(out, "column-matches")
    sites = table(out, "column-sources")
    select(out, grade, inventory(out), sites, matches, "column-", True)
    rows = []
    for n in ("3", "5"):
        for mode in ("all", "approved"):
            pool = [
                r
                for r in matches
                if r["k"] == n and (mode == "all" or grade[r["item"], "edit"]["pass"])
            ]
            compare = [r for r in pool if int(r["n"])]
            for feature, a, b, c in (
                ("middle", "hits", "other_hits", "covered"),
                ("both", "same", "other_same", "overlap"),
            ):
                rows.append(
                    [
                        n,
                        mode,
                        feature,
                        len(pool),
                        sum(int(r[a]) > 0 for r in pool),
                        len(compare),
                        sum(int(r[b]) > 0 for r in compare),
                        mean(int(r[c]) / int(r["n"]) for r in compare) if compare else "",
                    ]
                )
    write(out, "column-totals", "k subset measure edits hits compared other_hits other_rate", rows)


def extend(raw, out, private):
    a, _ = columns(raw)
    follow(
        raw, out, private, {i: step(v) for i, v in a.items()}, inventory(out), "column-", "column"
    )


if __name__ == "__main__":
    {"choose": choose, "extend": extend, "search": search}[sys.argv[1]](*map(Path, sys.argv[2:]))
