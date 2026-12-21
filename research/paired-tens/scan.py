"""Find exact word contrasts for the paired-tens test without inspecting the intervening prose."""

from collections import Counter, defaultdict
from itertools import groupby
from functools import lru_cache
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "when-four-hundred"))
import corpus as c  # noqa: E402

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
TEN = ABC[9:19]
VALUES = {x: (i % 9 + 1) * 10 ** (i // 9) for i, x in enumerate(ABC)}
BAD = re.compile("[^" + ABC + "]")
MASK = str.maketrans({x: "." for x in TEN})
ORIGINAL = {"الياقوت", "الناسوت"}
NAMED = {"BH00004", "BH00007", "BH00648"}


def pair(x):
    return "".join(sorted(x, key=TEN.index))


EAST = tuple(pair([x, TEN[-1 - i]]) for i, x in enumerate(TEN[:5]))
EXAMPLE = frozenset([pair("يق"), pair("نس")])
assert TEN == "يكلمنسعفصق" and all(sum(VALUES[c] for c in t) == 110 for t in EAST)


@lru_cache(maxsize=200000)
def unpack(word):
    if word.startswith(("وال", "فال")):
        word = word[1:]
    if len(word) < 4 or BAD.search(word):
        return "", ""
    key = word.translate(MASK)
    if key.count(".") < 2:
        return word, ""
    return word, key


@lru_cache(maxsize=150000)
def contrast(x, y):
    # Called after replacing every member of TEN with the same placeholder.
    if x == y:
        return None
    changed = [
        (i, a, b) for i, (a, b) in enumerate(zip(x, y, strict=True), 1) if a != b
    ]
    if len(changed) != 2:
        return None
    (i, a, b), (j, d, e) = changed
    if len({a, b, d, e}) != 4:
        return None
    s, t = pair(a + d), pair(b + e)
    if frozenset((s, t)) == EXAMPLE:
        return None
    return i, j, s, t


def sites(tokens):
    seen = defaultdict(list)
    for j, (y, key) in enumerate(tokens, 1):
        if not key or y in ORIGINAL:
            continue
        for i, x in reversed(seen[key]):
            if j - i > 38:
                break
            hit = contrast(x, y)
            if hit:
                p, q, a, b = hit
                yield dict(
                    first=i,
                    second=j,
                    word=x,
                    other=y,
                    place1=p,
                    place2=q,
                    letters1=a,
                    letters2=b,
                    local=int(j - i <= 19),
                    match=int(a in EAST and b in EAST),
                )
        seen[key].append((j, y))


def corpora(base, school, history):
    fam = {
        t["pin"]: t["main"]
        for t in c.read(HERE.parent / "text-families/components.csv")
    }
    blocked = {fam[k] for k in NAMED}
    for k, _, raw in c.inv.records(base):
        for p, text in enumerate(c.inv.paragraphs(raw), 1):
            yield k[:2], k, fam[k], fam[k] in blocked, p, c.inv.normalize(text).split()
    sys.path.insert(0, str(HERE.parent / "points-and-direction"))
    from school import samples
    from historical import pages

    for book in samples(school):
        for p, g in groupby(enumerate(book.at), lambda z: z[1][0]):
            yield "SH", book.key, book.key, False, p, [book.w[i] for i, _ in g]
    for k, p, s in pages(history):
        yield "ET", k, k, False, p, s.split()


def run(base, school, history, out):
    out.mkdir(exist_ok=True, parents=True)
    rows = []
    excluded = []
    first_order = {}
    counts = defaultdict(Counter)
    ids = defaultdict(set)
    pp = defaultdict(int)
    for author, k, fam, named, p, w in corpora(base, school, history):
        ids[author].add(k)
        pp[k] += 1
        t = [unpack(x) for x in w]
        if ORIGINAL.issubset({word for word, _ in t}):
            excluded.append(
                dict(author=author, pin=k, family=fam, section=p, named=int(named))
            )
        if k != fam or named:
            continue
        first_order[k] = author
        counts[author]["units"] += 1
        counts[author]["tokens"] += len(w)
        for site in sorted(sites(t), key=lambda r: (r["first"], r["second"])):
            rows.append(dict(author=author, pin=k, unit=pp[k], section=p, **site))
    dual = {r["family"] for r in excluded}
    chosen = []
    last = {}
    taken = Counter()
    rows.sort(key=lambda r: (r["author"], r["pin"], r["unit"], r["first"], r["second"]))
    for r in rows:
        r["dual"] = int(r["pin"] in dual)
        if not (r["local"] and r["match"]) or r["second"] - r["first"] < 3:
            continue
        key = (r["pin"], r["unit"])
        if r["first"] <= last.get(key, 0):
            continue
        last[key] = r["second"]
        taken[r["pin"]] += 1
        chosen.append(
            dict(
                author=r["author"],
                pin=r["pin"],
                number=taken[r["pin"]],
                section=r["section"],
                first=r["first"],
                second=r["second"],
                take1=r["second"] - 2,
                take2=r["second"] - 1,
            )
        )
    for author in sorted(counts):
        cts = counts[author]
        main = [k for k in first_order if first_order[k] == author]
        cts.update(
            records=len(ids[author]), used=len(main), dual=sum(k in dual for k in main)
        )
        cts["starts"] = sum(taken[k] for k in main)
        cts["max_pairs"] = max(taken[k] for k in main)
        cts["openings"] = sum(taken[k] >= 4 for k in main)
        cts["continued"] = sum(taken[k] >= 8 for k in main)
        cts["records_with_pairs"] = sum(taken[k] > 0 for k in main)
        print(author, dict(cts), flush=True)
    c.write(out / "sites.csv", rows)
    c.write(out / "cooccurrences.csv", sorted(excluded, key=lambda r: r["pin"]))
    c.write(
        out / "positions.csv",
        chosen,
        fields="author pin number section first second take1 take2".split(),
    )
    c.save(out / "coverage.json", counts)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
