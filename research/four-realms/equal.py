"""Compare two written Arabic forms, then learn a closed vocabulary of alternatives from BB."""

from collections import defaultdict, Counter
from itertools import product
from math import comb
from pathlib import Path
import sys

from realms import HERE, c

ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
V = dict(
    zip(
        ABJAD,
        (*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000),
        strict=True,
    )
)
Y, N = "الياقوت", "الناسوت"
ORIGINAL = {Y: (1, N), N: (-1, Y)}
NAMED = ("BH00004", "BH00007", "BH00648")
FAMILY = {
    r["pin"]: r["main"] for r in c.read(HERE.parent / "text-families/components.csv")
}
BLOCK = {FAMILY[k] for k in NAMED}
OLD = BLOCK | {r["family"] for r in c.read(HERE / "windows.csv")}


def value(s):
    return sum(V[x] for x in s)


def definite(token):
    if token.startswith(("وال", "فال")):
        token = token[1:]
    if len(token) > 2 and token.startswith("ال") and all(ch in V for ch in token):
        return token
    return ""


def frame(t):
    return t[5:] if len(t) == 7 and t[3] == "ا" else ""


def variable(t):
    return t[2] + t[4]


def distinct(a, b):
    return frame(a) and frame(a) == frame(b) and a[2] != b[2] and a[4] != b[4]


def forms(a, totals):
    out = []
    for t, count in sorted(totals.items()):
        if value(t) != 548 and frame(t) != "وت":
            continue
        out.append(
            dict(
                author=a,
                word=t,
                families=count,
                value=value(t),
                five=int(len(t) == 7),
                frame=int(frame(t) == "وت"),
                both=int(value(t) == 548 and frame(t) == "وت"),
            )
        )
    return out


def vocab(counts):
    lex = defaultdict(list)
    for t in counts:
        if t not in ORIGINAL and frame(t):
            lex[frame(t)].append(t)
    results = {}
    for f, options in lex.items():
        for t in sorted(options):
            peers = [s for s in options if distinct(t, s)]
            matches = [s for s in peers if value(s) == value(t)]
            ranked = sorted(peers, key=lambda s: (-counts[s], s))
            results[t] = dict(
                source=t,
                ending=f,
                source_families=counts[t],
                sum_letters=value(variable(t)),
                value=value(t),
                frame_choices=len(peers),
                equal_choices=len(matches),
                equal=" ".join(sorted(matches)),
                frequency=ranked[0] if ranked else "",
            )
    return dict(sorted(results.items()))


def response(w, i, step, match):
    for g in range(1, 20):
        j = i + g * step
        if not 0 <= j < len(w):
            break
        if w[j] and match(w[j]):
            return w[j], j + 1
    return "", 0


def occurrences(pin, p, w, main):
    # Both arms require a distinct word. Presence of a successor is never a selection rule.
    for i, t in enumerate(w):
        if t not in ORIGINAL:
            continue
        d, expected = ORIGINAL[t]
        for label, predicate in (
            ("frame", lambda x: frame(x) == "وت"),
            ("ending", lambda x: x.endswith("وت")),
        ):
            actual, j = response(w, i, d, lambda x: x != t and predicate(x))
            yield dict(
                pin=pin,
                paragraph=p,
                start=i + 1,
                word=t,
                scope=label,
                expected=expected,
                answer=actual,
                position=j,
                hit=int(actual == expected),
                main=int(main),
                family=FAMILY[pin],
                example=int(FAMILY[pin] in BLOCK),
                old=int(FAMILY[pin] in OLD),
            )


def apply(pin, p, w, keys):
    for i, t in enumerate(w):
        if t not in keys:
            continue
        info = keys[t]
        ans, j = response(w, i, 1, lambda x: distinct(t, x))
        y = info["equal"]
        z = info["frequency"]
        yield dict(
            pin=pin,
            paragraph=p,
            start=i + 1,
            word=t,
            predicted=y,
            frequent=z,
            answer=ans,
            position=j,
            letters=info["sum_letters"],
            alternatives=info["frame_choices"],
            hit=int(y == ans),
            baseline=int(z == ans),
        )


def sign(w, losses):
    return sum(comb(w + losses, i) for i in range(w, w + losses + 1)) / (
        2 ** (w + losses)
    )


def score(group):
    pairs = {tuple(sorted((r["word"], r["answer"]))) for r in group if r["hit"]}
    w = sum(r["hit"] > r["baseline"] for r in group)
    losses = sum(r["hit"] < r["baseline"] for r in group)
    return dict(
        n=len(group),
        works=len({x["pin"] for x in group}),
        pairs=len(pairs),
        sources=len({x["word"] for x in group}),
        different=sum(x["predicted"] != x["frequent"] for x in group),
        answer_present=sum(bool(x["answer"]) for x in group),
        numerical=sum(x["hit"] for x in group),
        frequency=sum(x["baseline"] for x in group),
        wins=w,
        losses=losses,
        one_sided=sign(w, losses),
    )


def specific(group):
    return dict(
        n=len(group),
        hits=sum(x["hit"] for x in group),
        answers=Counter(x["answer"] or "-" for x in group),
    )


def first(data, by):
    seen = set()
    for row in data:
        k = tuple(row[p] for p in by)
        row["first"] = int(k not in seen)
        seen.add(k)


def main(folder, out):
    assert (
        len(V) == 28
        and value(Y) == value(N) == 548
        and value("ياقوت") == value("ناسوت") == 517
    )
    assert value("يق") == value("نس") == value("علي") == 110
    assert [x + y for x, y in product(ABJAD, repeat=2) if value(x + y) == 110] == [
        x + y for x, y in zip(ABJAD[9:19], ABJAD[9:19][::-1])
    ]
    out.mkdir(exist_ok=True, parents=True)
    keys = {}
    testing = []
    original = []
    dictionary = []
    results = {}
    for a in ("BB", "BH"):
        counts = Counter()
        total = 0
        for pin, m, raw in c.inv.records(folder, a):
            main = FAMILY[pin] == pin
            family_terms = set()
            if main:
                total += 1
            for p, s in enumerate(c.inv.paragraphs(raw), 1):
                w = [definite(t) for t in c.inv.normalize(s).split()]
                original.extend(occurrences(pin, p, w, main))
                if not main:
                    continue
                family_terms.update(t for t in w if t)
                if a == "BH" and FAMILY[pin] not in BLOCK:
                    testing.extend(apply(pin, p, w, keys))
            counts.update(family_terms)
        if a == "BB":
            lex = vocab(counts)
            keys = {k: v for k, v in lex.items() if v["equal_choices"] == 1}
            c.write(out / "choices.csv", list(lex.values()))
            results["training"] = dict(
                sources=len(lex),
                eligible=len(keys),
                ambiguous=sum(r["equal_choices"] > 1 for r in lex.values()),
                single_frame=sum(r["frame_choices"] == 1 for r in keys.values()),
                different=sum(r["frequency"] != r["equal"] for r in keys.values()),
                sum_110=sum(r["sum_letters"] == 110 for r in keys.values()),
            )
        values = forms(a, counts)
        dictionary.extend(values)
        results[a] = dict(
            representatives=total,
            terms=len(counts),
            worth548=sum(v["value"] == 548 for v in values),
            worth548_five=sum(v["value"] == 548 and v["five"] for v in values),
            frame=sum(v["frame"] for v in values),
            both=sum(v["both"] for v in values),
        )
    for group in (testing, original):
        group.sort(key=lambda x: (x["pin"], x["paragraph"], x["start"]))
    first(testing, ["pin"])
    first(original, ["pin", "word", "scope"])
    for a in ("BB", "BH"):
        for direction, term in (("forward", Y), ("back", N)):
            g = [
                r
                for r in original
                if r["pin"].startswith(a) and r["word"] == term and r["main"]
            ]
            for scope in ("frame", "ending"):
                h = [r for r in g if r["scope"] == scope]
                for subset, kept in (
                    ("all", h),
                    ("first", [r for r in h if r["first"]]),
                    ("other_first", [r for r in h if r["first"] and not r["old"]]),
                    ("other_all", [r for r in h if not r["old"]]),
                ):
                    results["/".join((a, direction, scope, subset))] = specific(kept)
    for name, g in (("all", testing), ("first", [r for r in testing if r["first"]])):
        results["transfer/" + name] = score(g)
        results["transfer/" + name + "/110"] = score(
            [r for r in g if r["letters"] == 110]
        )
    only110 = [dict(r) for r in testing if r["letters"] == 110]
    first(only110, ["pin"])
    results["transfer/first_110"] = score([r for r in only110 if r["first"]])
    c.write(out / "vocabulary.csv", dictionary)
    c.write(out / "rubies.csv", original)
    fields = "pin paragraph start word predicted frequent answer position letters alternatives hit baseline first".split()
    c.write(out / "transfer.csv", testing, fields)
    c.save(out / "numerical.json", results)
    for k, v in results.items():
        if (
            k
            in (
                "BB",
                "BH",
                "training",
                "transfer/first",
                "transfer/all",
                "transfer/first_110",
            )
            or "/forward/frame/" in k
        ):
            print(k, v)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
