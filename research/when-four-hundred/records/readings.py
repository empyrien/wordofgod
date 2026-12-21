"""A direct test of BB00029 and a conditional comparison learned only from BB."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import sys

FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parent))
from corpus import HERE, read, write, save, corpora, position, ids  # noqa: E402
from measure import A, T, number, total, signature  # noqa: E402
from other_horizons import exposure, span_start  # noqa: E402
from face import older  # noqa: E402
from freeze import windows, duplicates  # noqa: E402


PREP = set("في من عن الي علي و".split())
LABELS = {
    "record": ("عليين عليون", "سجين"),
    "divine": ("لاهوت", "ناسوت"),
    "dominion": ("جبروت", "ملكوت"),
}
UPPER = {
    prefix + article + x: (fam, side)
    for fam, both in LABELS.items()
    for side, s in enumerate(both)
    for x in s.split()
    for article in ("", "ال")
    for prefix in ("", "و", "ف", "ب", "ل")
}
ADJ = {("اكمل", "احسن"), ("احسن", "اجمل")}
ORDER = {"+": (A, T), "-": (T, A)}
NOUN = {0: T, 1: A}
SCOPE = {
    "all": {"added", "recorded", "unlisted", "exposed"},
    "base": {"recorded", "unlisted"},
    "added": {"added"},
    "exposed": {"exposed"},
}


def cue(w, i, skip):
    j = i - 1
    if j >= 0 and skip and w[j] in PREP:
        j -= 1
    return w[j] if j >= 0 and w[j] not in {A, T} else ""


def pairs(pos):
    for a, b in zip(pos, pos[1:]):
        if b - a <= 40:
            yield a, b


def records(w):
    """Outputs depend only on visible positions, with eligibility as given in plan.md."""
    by = defaultdict(list)
    nouns = []
    for i, x in enumerate(w):
        if x in (A, T):
            nouns.append(i)
        if x in UPPER:
            family, side = UPPER[x]
            by[family].append(i)
            if i + 2 < len(w):
                yield ("one", family, (i,), (i + 2,), w[i + 1] == "في", (NOUN[side],))
        a = x[1:] if x.startswith("ب") else x
        if a in {"احسن", "اكمل", "اجمل"} and i + 4 < len(w) and w[i + 2] == "و":
            b = w[i + 3]
            if (a, b) in ADJ or (b, a) in ADJ:
                out = (A, T) if (a, b) in ADJ else (T, A)
                yield ("elative", "elative", (i, i + 3), (i + 1, i + 4), False, out)
    for fam, pp in by.items():
        for i, j in pairs(pp):
            poles = (UPPER[w[i]][1], UPPER[w[j]][1])
            if poles[0] == poles[1]:
                continue
            for delta in (2, -2, -1, 1, 3):
                where = (i + delta, j + delta)
                if where[0] < 0 or where[1] >= len(w) or {i, j} & set(where):
                    continue
                fi = delta == 2 and w[i + 1] == w[j + 1] == "في"
                yield (
                    f"both{delta:+}",
                    fam,
                    (i, j),
                    where,
                    fi,
                    tuple(map(NOUN.get, poles)),
                )
    for i, j in pairs(nouns):
        yield ("order", "order", (), (i, j), False, ())


def collect_stat(ps):
    seen = set()
    for w in ps.values():
        for i, t in enumerate(w):
            if t not in {A, T}:
                continue
            seen.add(t)
            for fmt in ("skip", "plain"):
                v = cue(w, i, fmt == "skip")
                if v:
                    seen.add((fmt, v, t))
    return seen


def strength(tab, v, fmt, omit=frozenset()):
    def count(x):
        return tab[x] - int(x in omit)

    u, d = count((fmt, v, T)), count((fmt, v, A))
    if u == d == 0:
        return Fraction(1), 0
    return Fraction((u + 1) * (count(A) + 2), (d + 1) * (count(T) + 2)), u + d


def decide(tab, terms, fmt, omit=frozenset()):
    (left, a), (right, b) = [strength(tab, c, fmt, omit) for c in terms]
    out = ""
    if all(terms) and left != right:
        out = " ".join(ORDER["+" if right > left else "-"])
    return {
        "both": out if a and b else "",
        "one": out,
        "a": str(left),
        "b": str(right),
        "seen": int(a > 0) + int(b > 0),
    }


def masked(w, idx):
    return signature(
        "/".join(
            " ".join(
                "_" if j in idx else w[j]
                for j in range(max(i - 5, 0), min(i + 6, len(w)))
            )
            for i in idx
        )
    )


def numbered(row):
    return tuple(map(int, row["at"].split()[0].split(".")))


def annotations(rows, selected, volumes):
    drop, prev, _ = older()
    drop.update(ids((FOLDER / "seen.txt").read_bytes()))
    local = [
        {"panel": "BH", "id": r["id"], "at": c, "end": "horizon"}
        for r in rows
        if r["group"] != "BB"
        for c in r["at"].split()
    ]
    ledgers = exposure(local, selected)
    for name in ("face", "elsewhere", "thousand", "upon"):
        for r in read(HERE / (name + "-guesses.csv")):
            if r["id"] not in selected:
                continue
            for point in r["at"].split():
                if point == "∅":
                    continue
                prev.add((r["id"], int(point.split(".")[0])))
                ledgers[r["id"], point].add(name)
    check = set()
    for r in rows:
        if r["group"] == "BB":
            continue
        k = r["id"]
        target = r["at"].split()
        n = numbered(r)[0]
        check.update(
            windows(selected[k][n], int(pt.split(".")[1]) - 1) for pt in target
        )
    copies = duplicates(check, volumes)
    for r in rows:
        k = r["id"]
        n = numbered(r)[0]
        terms = r["at"].split()
        tags = sorted(set().union(*(ledgers[k, t] for t in terms)))
        win = [windows(selected[k][n], int(t.split(".")[1]) - 1) for t in terms]
        clipped = (
            "short"
            if not all(win)
            else "copy"
            if any(u in copies for u in win)
            else "clear"
        )
        r.update(
            earlier=" ".join(tags),
            para=int((k, n) in prev),
            work=int(k in drop),
            library=clipped if r["group"] != "BB" else "",
            strict=int(
                r["group"] == "unlisted"
                and not tags
                and (k, n) not in prev
                and k not in drop
                and clipped == "clear"
            ),
        )


def collect(opts):
    bb = Counter()
    rows = []
    sizes = Counter()
    selected = {}
    for group, k, ps, lang in corpora(opts.collection, opts.updated):
        sizes[group] += 1
        if group == "BB":
            bb.update(collect_stat(ps))
        for n, w in ps.items():
            for kind, fam, places, target, fi, answer in records(w):
                if group == "BB" and kind == "order":
                    continue
                selected[k] = ps
                row = dict(
                    group=group,
                    id=k,
                    lang=lang,
                    kind=kind,
                    family=fam,
                    at=" ".join(position(n, p) for p in target),
                    anchors=" ".join(position(n, p) for p in places),
                    labels=" ".join(w[p] for p in places),
                    fi=int(fi),
                    masked=masked(w, target),
                    guess=" ".join(answer),
                )
                for fmt in ("skip", "plain"):
                    terms = (
                        [cue(w, p, fmt == "skip") for p in target]
                        if kind == "order"
                        else ["", ""]
                    )
                    # Skip exactly one preposition. No target identity enters the two cues.
                    assert not (kind == "order" and any(t in (A, T) for t in terms))
                    rank = decide(bb, terms, fmt)
                    row[fmt + "_left"], row[fmt + "_right"] = terms
                    row.update({fmt + "_" + key: val for key, val in rank.items()})
                rows.append(row)
    rows.sort(key=lambda r: (r["id"], numbered(r), r["at"], r["kind"], r["family"]))
    annotations(rows, selected, opts.volumes)
    return rows, selected, bb, dict(sizes)


def train(bb):
    return [
        dict(
            fmt=fmt,
            word=x,
            short=bb[fmt, x, A],
            long=bb[fmt, x, T],
            total_short=bb[A],
            total_long=bb[T],
            rank=str(strength(bb, x, fmt)[0]),
        )
        for fmt, x in sorted({key[:2] for key in bb if isinstance(key, tuple)})
    ]


def count(rows):
    summary = Counter()
    for r in rows:
        if r["group"] == "BB":
            continue
        if r["kind"] not in ("order", "one", "elative", "both+2"):
            continue
        family = (
            "all" if r["group"] in {"recorded", "unlisted", "exposed"} else r["group"]
        )
        summary[(family, r["family"], r["kind"])] += 1
    print("Available locations only", sorted(summary.items()))
    for fmt in ("skip", "plain"):
        for rule in ("both", "one"):
            sel = [r for r in rows if r[fmt + "_" + rule] and r["kind"] == "order"]
            print(fmt, rule, len(sel), len({r["id"] for r in sel}))
            for name, groups in SCOPE.items():
                if name == "all":
                    continue
                rr = [r for r in sel if r["group"] in groups]
                if rr:
                    print(
                        name, len(rr), rr[0]["id"], rr[0]["at"], rr[0][fmt + "_" + rule]
                    )
    for kind in ("one", "both+2", "elative"):
        for family in (*LABELS, "elative"):
            rr = [
                r
                for r in rows
                if r["group"] != "BB" and r["kind"] == kind and r["family"] == family
            ]
            if rr:
                print(
                    kind,
                    family,
                    "fi",
                    sum(t["fi"] for t in rr),
                    "prior free",
                    sum(not t["earlier"] for t in rr),
                    "strict",
                    sum(t["strict"] for t in rr),
                    rr[0]["id"],
                    rr[0]["at"],
                    rr[0]["guess"],
                )


def checks():
    assert [span_start(x) for x in ("before2", "before1", "1", "2")] == [-1, 0, 1, 2]
    assert {
        r[0]
        for r in records(
            "صور العليين في التبيان و يعرف ابطال صور السجين في البيان".split()
        )
    } >= {"one", "both+2", "order"}
    one = [
        r
        for r in records("صور العليين في خ و يعرف ابطال صور السجين في ي".split())
        if r[0] == "both+2"
    ]
    assert one[0][3:] == ((3, 10), True, (T, A))
    assert next(
        r for r in records("السجين في ك و عليون في ب".split()) if r[0] == "both+2"
    )[-1] == (A, T)
    assert not any(r[0] == "both+2" for r in records("السجين في عليون في ب".split()))
    assert list(records("السجين في".split())) == []
    assert next(records("باحسن ر و اجمل و".split()))[-1] == (A, T)
    assert next(records("اجمل ب و احسن ج".split()))[-1] == (T, A)
    assert cue(["و", T], 1, True) == ""
    tab = Counter(collect_stat({1: [*"السماء في".split(), T, "ارض", A, "ارض", A]}))
    assert tab["skip", "ارض", A] == 1
    for x, y in ((A, T), (T, A), (A, A), (T, T)):
        w = ["السماء", "في", x, "ارض", y]
        assert (
            decide(tab, [cue(w, j, True) for j in (2, 4)], "skip")["both"]
            == T + " " + A
        )
    assert not decide(tab, ["السماء", "لم"], "skip")["both"]
    assert not decide(tab, ["السماء", "ارض"], "skip", set(tab))["one"]
    assert not decide(tab, ["", "ارض"], "plain")["one"]
    assert not list(pairs([0, 41]))
    assert list(pairs([0, 40])) == [(0, 40)]
    assert total(A) == 94 and total(T) == 494 and number(A, T) == 400


def arguments():
    parser = argparse.ArgumentParser()
    for arg in ("collection", "updated", "volumes"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--out", type=Path, default=FOLDER)
    return parser.parse_args()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    args = arguments()
    r, s, b, v = collect(args)
    count(r)
    write(args.out / "guesses.csv", r)
    write(args.out / "bb-ranks.csv", train(b))
    save(args.out / "sources.json", v)
    print("Saved", len(r), "locations, with the BH words still withheld.")
