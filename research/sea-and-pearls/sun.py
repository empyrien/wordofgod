"""Exact written word values in five positions. See sun-plan.md."""

from collections import Counter, defaultdict
from functools import lru_cache
import argparse
import csv
import json
from pathlib import Path

from wisdom import A, T, W, exposures
from compare import HERE, paragraphs
from stars import records
from exchange import emit

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
RANK = {c: (i % 9 + 1) * 10 ** (i // 9) for i, c in enumerate(ABC)}
LETTER = {v: c for c, v in RANK.items()}
SUN = "شمس"
assert len(RANK) == len(LETTER) == 28


@lru_cache(None)
def amount(word):
    if word and all(c in RANK for c in word):
        return sum(RANK[c] for c in word)
    return None


def toggle(a, m):
    c = LETTER.get(amount(m))
    if not c:
        return ""
    return "ال" + (a[3:] if a[2] == c else c + a[2:])


def prefix(a, b):
    if len(a) > len(b):
        return prefix(b, a)
    return b[2] if a[2:] == b[3:] else ""


def noun(x):
    return x.startswith("ال") and len(x) >= 5


def exclusion():
    old = {k for k in exposures() if k.startswith("BH")}
    summary = {"earlier": len(old)}
    for source in ("wisdom", "transfer"):
        with (HERE / (source + ".csv")).open(encoding="utf8") as file:
            ids = {r["id"] for r in csv.DictReader(file) if r["id"].startswith("BH")}
        summary[source] = len(ids - old)
        old |= ids
    summary["BH00948"] = int("BH00948" not in old)
    old.add("BH00948")
    summary["total"] = len(old)
    return old, summary


def row(key, n, w, i, b, joined, old):
    a, m, x = w[i : i + 3]
    p = key[:2] if key[:2] in {"AB", "BH", "BB"} else "BRL"
    av, mv, bv = [amount(t) for t in (a, m, b)]
    valid = None not in (av, mv, bv)
    delta = abs(av - bv) if valid else None
    # Even a word with an unscored letter in X can stand in the unchanged position.
    return dict(
        panel=p,
        id=key,
        paragraph=n,
        start=i + 1,
        earlier=" ".join(w[i - 2 : i]) if i >= 2 else "",
        a=a,
        m=m,
        x=x,
        b=b,
        joined=joined,
        exposed=int(key in old),
        av=av,
        mv=mv,
        bv=bv,
        delta=delta,
        agrees=int(delta == mv) if valid else "",
        extra=prefix(a, b) if noun(b) else "",
        guess=toggle(a, m),
    )


def harvest(volumes, collection, excluded):
    frames, joins, pairs, guesses = [], [], [], []
    seen = Counter()
    freq = defaultdict(Counter)
    answers = defaultdict(Counter)
    local = defaultdict(Counter)
    for work in records(volumes, collection):
        k = work.key
        p = k[:2] if k[:2] in {"AB", "BH", "BB"} else "BRL"
        seen[p] += 1
        set_in_work = set(work.w)
        freq[p].update(set_in_work)
        for n, w in paragraphs(work):
            for j in range(1, len(w) - 1):
                z = w[j]
                if z == "و" and k not in excluded and noun(w[j - 1]):
                    answers[p, w[j - 1]][w[j + 1]] += 1
                    local[k, w[j - 1]][w[j + 1]] += 1
                if j < 3 or not noun(w[j - 3]) or not noun(w[j - 1]):
                    continue
                a, m, x = w[j - 3 : j]
                b = w[j + 1] if z == "و" else z[1:] if z.startswith("وال") else ""
                if (a, b) in {(A, T), (T, A)}:
                    pairs.append(row(k, n, w, j - 3, b, int(z != "و"), excluded))
                if len(m) < 3 or not b:
                    continue
                if z == "و":
                    r = row(k, n, w, j - 3, b, 0, excluded)
                    if r["guess"]:
                        r["in_target"] = int(r["guess"] in set_in_work)
                        guesses.append(r)
                    if noun(b):
                        frames.append(r.copy())
                elif noun(b):
                    joins.append(row(k, n, w, j - 3, b, 1, excluded))
            # A joined token can stand last in the paragraph.
            if len(w) >= 4 and w[-1].startswith("وال") and noun(w[-4]) and noun(w[-2]):
                a, m, x, b = w[-4], w[-3], w[-2], w[-1][1:]
                r = row(k, n, w, len(w) - 4, b, 1, excluded)
                if (a, b) in {(A, T), (T, A)}:
                    pairs.append(r)
                if len(m) >= 3 and noun(b):
                    joins.append(r)
    scored = []
    cache = {}
    for r in guesses:
        k, p, x, b = (r[f] for f in ("id", "panel", "x", "b"))
        word = r["guess"]
        count = freq[p][word] - r["in_target"]
        if (k, x) not in cache:
            c = answers[p, x] - local[k, x]
            cache[k, x] = min(c, key=lambda w: (-c[w], w), default="")
        base = cache[k, x]
        scored.append(
            dict(
                **r,
                others=count,
                eligible=int(count > 0 and len(word) >= 5),
                baseline=base,
                exact=int(word == b),
                ordinary=int(base == b),
            )
        )
    return seen, frames, joins, pairs, scored


def key(r, extra=False):
    return (r["earlier"] if extra else "", r["m"], r["x"], *sorted((r["a"], r["b"])))


def coordinates(group):
    return " ".join(f"{r['id']}:{r['paragraph']}.{r['start']}" for r in group)


def survey(panel, rows, length):
    one = [r for r in rows if r["panel"] == panel and (length == 5 or r["earlier"])]
    groups = defaultdict(lambda: [[], []])
    for r in one:
        if r["a"] != r["b"]:
            groups[key(r, length == 7)][int(r["a"] > r["b"])].append(r)
    types = []
    for (pre, m, x, a, b), (forward, reverse) in sorted(groups.items()):
        both = bool(
            forward and reverse and len({r["id"] for r in forward + reverse}) > 1
        )
        r = (forward or reverse)[0]
        types.append(
            dict(
                panel=panel,
                spacing="",
                length=length,
                earlier=pre,
                a=a,
                m=m,
                x=x,
                b=b,
                av=amount(a),
                mv=amount(m),
                bv=amount(b),
                delta=r["delta"],
                agrees=r["agrees"],
                extra=r["extra"],
                mirror=int(both),
                ab=len(forward),
                ba=len(reverse),
                first=coordinates(forward),
                last=coordinates(reverse),
            )
        )
    valid = [r for r in types if r["agrees"] != ""]
    mirrors = [r for r in types if r["mirror"]]
    assessed = [r for r in valid if r["mirror"]]
    return types, dict(
        positions=len(one),
        same=sum(r["a"] == r["b"] for r in one),
        unmapped=sum(r["agrees"] == "" and r["a"] != r["b"] for r in one),
        matched=sum(r["agrees"] == 1 for r in one),
        types=len(types),
        assessed=len(valid),
        agreements=sum(r["agrees"] for r in valid),
        front_letter=sum(bool(r["extra"]) for r in valid),
        front_matches=sum(bool(r["extra"]) and r["agrees"] for r in valid),
        mirrored=len(mirrors),
        both_assessed=len(assessed),
        both_matched=sum(r["agrees"] for r in assessed),
        both_front=sum(bool(r["extra"]) for r in assessed),
        both_front_matched=sum(bool(r["extra"]) and r["agrees"] for r in assessed),
    )


def performance(data):
    return dict(
        n=len(data),
        letter=sum(r["exact"] for r in data),
        ordinary=sum(r["ordinary"] for r in data),
        novel_pairs=len(
            {
                tuple(sorted((r["a"], r["b"])))
                for r in data
                if r["exact"] and {r["a"], r["b"]} != {A, T}
            }
        ),
    )


def measures(rows):
    result = {}
    for title, data in (
        ("all", rows),
        ("remaining", [r for r in rows if not r["exposed"]]),
    ):
        for tag, subset in (
            ("wide", data),
            ("attested", [r for r in data if r["eligible"]]),
        ):
            first = {}
            for r in subset:
                first.setdefault(r["id"], r)
            result[title + "_" + tag] = dict(
                sites=performance(subset), first=performance(list(first.values()))
            )
    return result


def by_image(frames, pairs, p):
    exact = [r for r in pairs if r["panel"] == p]
    with_sun = [r for r in frames if r["panel"] == p and r["m"] == SUN]

    def two(r):
        return {r["a"], r["b"]} == {A, T}

    def detail(data):
        return dict(
            n=len(data),
            same_pair=sum(two(r) for r in data),
            same_pair_wisdom=sum(two(r) and r["x"] == W for r in data),
            either_starts=sum(r["a"] in (A, T) for r in data),
            wisdom=sum(r["x"] == W for r in data),
        )

    return dict(
        pair=len(exact),
        with_sun=sum(r["m"] == SUN for r in exact),
        joined=sum(r["joined"] for r in exact),
        sun=detail(with_sun),
        sun_wisdom=detail([r for r in with_sun if r["x"] == W]),
    )


def run(volumes, collection, out):
    old, excluded = exclusion()
    seen, frames, joins, pairs, scored = harvest(volumes, collection, old)
    out.mkdir(exist_ok=True, parents=True)
    result = dict(
        exclusions=excluded, counts=seen, surveys={}, predictions={}, images={}
    )
    saved = []
    for p in ("BH", "BB", "AB", "BRL"):
        for s, inputs in (("separate", frames), ("wide", frames + joins)):
            for length in (5, 7):
                data, info = survey(p, inputs, length)
                for item in data:
                    item["spacing"] = s
                result["surveys"][f"{p}_{s}_{length}"] = info
                if s == "separate" and length == 5:
                    saved.extend(data)
                else:
                    saved.extend(r for r in data if r["mirror"] or r["agrees"] == 1)
        result["predictions"][p] = measures([r for r in scored if r["panel"] == p])
        result["images"][p] = by_image(frames, pairs, p)
    emit(out, "sun-types", saved)
    emit(out, "sun-forecast", scored)
    emit(out, "sun-words", pairs)
    (out / "sun.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    print(seen, excluded)
    for p in seen:
        print(
            p,
            result["surveys"][p + "_separate_5"],
            result["predictions"][p]["remaining_attested"],
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("volumes", type=Path)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.volumes, args.collection, args.out)
