"""Directional evidence from spelling. Keep numbers, letters and ordinals separate."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys
import zipfile
from names import inputs, panel, HERE, write, dump
from sources import inv
from diadem import LOOK, sites, kind, combos, locs
from amounts import VALUES

JOHN = "c70abc88590558316ebe4317c2548634f967ab78bc4fb6ffed05f3060d2567dd"
SIGNS = "عمزي"
ALL = sorted("".join(p) for p in permutations(SIGNS))
PREFIX = ("", "و", "ف", "ال", "وال", "فال")
FORMS = {p + s: s for s in ALL for p in PREFIX}


def gospel(source):
    with zipfile.ZipFile(source) as z:
        assert z.getinfo("arb-vd_vpl.txt").file_size < 30_000_000
        s = z.read("arb-vd_vpl.txt").decode("utf-8-sig")
    lines = [v for v in s.splitlines() if v.startswith(("JOH 14:", "JOH 15:", "JOH 16:"))]
    assert len(lines) == 91 and sha256("\n".join(lines).encode()).hexdigest() == JOHN
    result = []
    for v in lines:
        _, ref, t = v.split(" ", 2)
        for i, w in enumerate(inv.normalize(t).split(), 1):
            if w in FORMS:
                result.append(("John", ref, i, FORMS[w], w, int(w == FORMS[w])))
    write("john-forms.csv", "panel verse word form token exact", result)


def open_letters(x, e):
    return "".join(LOOK[x.w[p]][1] for p in e[2:4])


def prescribed(x, e):
    t = open_letters(x, e)
    return t[::-1] if e[4] in ("after", "crown", "crown_loose") else t


def chain(x, e, f):
    a = open_letters(x, e)
    b = open_letters(x, f)
    # Shared middle is only present with 'before ... before'. For competing
    # directions retain a value only when a total order is specified.
    if e[3] == f[2]:
        both = e[4] == f[4] and e[4] in ("before", "after")
        s = a + b[1:]
        return [s, (s if e[4] == "before" else s[::-1]) if both else "", s[::-1], a + b]
    return [a + b, prescribed(x, e) + prescribed(x, f), (a + b)[::-1], a + b[::-1]]


def nearby(x, i, j, a):
    if not a:
        return [""] * 4
    forms = {q + a for q in PREFIX}
    parts = []
    for h in (40, 150):
        loc = list(range(max(0, i - h), i)) + list(range(j + 1, min(j + 1 + h, len(x.w))))
        for choices in ({a}, forms):
            parts.append(x.refs([p for p in loc if x.w[p] in choices]))
    return parts


def test(x, rows):
    for i, t in enumerate(x.w):
        if t in FORMS:
            rows["token"].append((panel(x), x.key, x.loc(i), FORMS[t], t, int(t == FORMS[t])))
    ev = sites(x)
    for e in ev:
        i, j, first, last, op = e
        raw = open_letters(x, e)
        inputs0 = winputs(x, e)
        tag = (panel(x), x.key, x.loc(i), x.loc(j), op, kind(x, e), inputs0, raw)
        if op in ("before", "after", "crown", "crown_first", "crown_loose", "crown_first_loose"):
            right = prescribed(x, e)
            rows["matches"].append(
                (
                    *tag,
                    right,
                    int(right != right[::-1]),
                    int(x.at[first][0] == x.at[last][0]),
                    *nearby(x, i, j, right),
                    *nearby(x, i, j, right[::-1]),
                )
            )
        elif op != "middle_head" or x.key.startswith(("BH", "BB")):
            rows["other"].append((*tag, " ".join(x.w[min(first, last, i) : max(first, last, j) + 1])))
    for e, f in combos(ev):
        four = chain(x, e, f)
        prompt = winputs(x, e) + " | " + winputs(x, f)
        group = (
            panel(x),
            x.key,
            e[4],
            f[4],
            locs(x, e),
            locs(x, f),
            kind(x, e) + kind(x, f),
            prompt,
            int(e[3] == f[2]),
            int(x.at[e[0]][0] == x.at[f[1]][0]),
        )
        rows["chain"].append((*group, *four))
        if x.key == "BH01217":
            assert four == list(("عمزي", "معزي", "يزمع", "عميز"))
            assert [VALUES[g] for g in four[0]] == [70, 40, 7, 10]
        for order, t in zip(("encounter", "rule", "reverse", "other_or_double"), four):
            rows["found"].append((*group, order, t, *nearby(x, e[0], f[1], t)))


def winputs(x, e):
    return x.w[e[2]] + " " + x.w[e[3]]


def main(*args):
    if len(args) == 7:
        gospel(Path(args[6]))
    rows = defaultdict(list)
    for x in inputs(args[:6]):
        test(x, rows)
    h = "panel work start end operator forms inputs raw"
    k = "panel work op1 op2 first second kind inputs overlap same_p"
    for q, n, labels in [
        (
            "matches",
            "operators.csv",
            h + " stated distinct same_p lit40 broad40 lit150 broad150 opp40 alt40 opp150 alt150",
        ),
        ("other", "near-crown.csv.gz", h + " context"),
        ("chain", "chains.csv", k + " raw stated reverse other_or_double"),
        ("found", "chain-hits.csv", k + " reading word lit40 broad40 lit150 broad150"),
        ("token", "john-comparison.csv.gz", "panel work pos form token exact"),
    ]:
        write(n, labels, rows[q])
    rows["token"].extend(
        (r["panel"], r["verse"], r["word"], r["form"], r["token"], int(r["exact"]))
        for r in csv.DictReader((HERE / "john-forms.csv").open(encoding="utf8"))
    )
    counts = []
    for a in sorted(
        set(r[0] for r in rows["token"])
        | {"BB", "BH", "John", "SA", "SK", "AB", "BRL", "Q", "ET", "IT"}
    ):
        group = [r for r in rows["token"] if r[0] == a]
        for s in ALL:
            found = [r for r in group if r[3] == s]
            counts.append(
                (
                    a,
                    s,
                    sum(r[5] for r in found),
                    len(found),
                    len({r[1] for r in found if r[5]}),
                    len({r[1] for r in found}),
                    " ".join(sorted(set(r[4] for r in found))),
                )
            )
    write("permutations-of-four.csv", "panel form exact relaxed works_exact works forms", counts)
    stats = {}
    for a in ("BB", "BH", "AB", "SA", "SK", "BRL"):
        items = [r for r in rows["matches"] if r[0] == a and r[4] in ("before", "after")]
        joint = [r for r in rows["found"] if r[0] == a]
        stats[a] = dict(
            total=len(items),
            kinds=Counter(r[5] for r in items),
            cases=len(joint) // 4,
            hits=Counter(r[10] for r in joint if r[-1]),
        )
        for ty, g in [
            ("all", items),
            ("letters_only", [r for r in items if r[5] == "LL"]),
            ("numbers_only", [r for r in items if r[5] == "NN"]),
        ]:
            s = [r for r in g if r[9]]
            stats[a][ty] = {"distinct": len(s)}
            for ix, t in enumerate(("literal40", "broad40", "literal150", "broad150")):
                stats[a][ty][t] = Counter(
                    str(int(bool(r[11 + ix]))) + str(int(bool(r[15 + ix]))) for r in s
                )
    dump("operator-counts.json", stats)


if __name__ == "__main__":
    main(*sys.argv[1:])
