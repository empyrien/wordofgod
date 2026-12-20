"""Two markers in the last pair of the Book of Names. Separate forecasts from other exposed comparisons."""

from collections import Counter, defaultdict
from itertools import chain
from math import comb
from pathlib import Path
import csv
import sys

from five_verses import BASE, segment, balanced
from names import HERE, write, dump, panel
from sources import inv, pack, works
from school import samples
from forecast import brl

USED = {85, 198, 240, 338, 422, 1304}
EP = ("المهيمن القيوم", "العزيز المحبوب")
KIND = {"له ما": "W", "له ملك": "K"}


def find(toks):
    s = " ".join(toks)
    return (
        next((v for u, v in KIND.items() if u in [a + " " + b for a, b in zip(toks, toks[1:])]), ""),
        int("لا اله الا" in s),
        "".join(str(i + 1) for i, g in enumerate(EP) if g in s),
    )


def pair(x, i, j):
    w = x.w
    assert {BASE[w[i]], BASE[w[j]]} == {4, 5}
    left = w[i + 1 : min(j, i + 31)]
    end = next(
        (b for b in range(j + 1, min(len(w), j + 31)) if BASE.get(w[b]) in (4, 5)), min(j + 31, len(w))
    )
    right = w[j + 1 : end]
    f, _, _ = find(left[:6])
    g, _, _ = find(right[:6])
    _, first, p = find(left)
    _, second, q = find(right)
    order = "".join(str(BASE[w[h]]) for h in [i, j])
    return (
        x.loc(i),
        x.loc(j),
        order,
        j - i,
        int(x.at[i][0] == x.at[j][0]),
        int(not left or left in (["و"], ["ف"])),
        f or "-",
        g or "-",
        {"WK": "54", "KW": "45"}.get(f + g, ""),
        first,
        second,
        p or "-",
        q or "-",
        int(first and second),
        int((p, q) in (("1", "2"), ("2", "1"))),
    )


def exact(records, blocked):
    margins = defaultdict(list)
    for block, actual, predicted in records:
        margins[block if blocked else 0].append((actual, predicted))
    dist = {0: 1}
    for rows in margins.values():
        n = len(rows)
        m = sum(i for i, j in rows)
        h = sum(j for i, j in rows)
        nxt = Counter()
        for c, size in dist.items():
            for a in range(max(h + m - n, 0), min(h, m) + 1):
                nxt[c + a] += size * comb(m, a) * comb(n - m, h - a)
        dist = nxt
    score = sum(i * j for _, i, j in records)
    return sum(n for i, n in dist.items() if i >= score) / sum(dist.values())


def evaluate(triples):
    n = len(triples)
    positives = sum(i for k, i, j in triples)
    guesses = sum(j for k, i, j in triples)
    correct = sum(i == j for k, i, j in triples)
    tp = sum(i * j for k, i, j in triples)
    return dict(
        n=n,
        base=n - positives,
        positive=positives,
        predict54=guesses,
        tp=tp,
        correct=correct,
        p=exact(triples, False) if n else None,
        blocks=exact(triples, True) if n else None,
    )


def sections(path):
    raw = next(r for k, m, r in inv.records(path, "BB00003") if k == "BB00003")
    groups = [u for u in segment(inv.paragraphs(raw)) if u["eligible"]]
    frozen = list(csv.DictReader((HERE / "opening-five.csv").open(encoding="utf8")))
    table = {
        int(r["unit"]): r
        for r in frozen
        if r["mode"] == "1" and r["family"] == "praise" and r["limit"] == "300" and int(r["all5"])
    }
    for index, u in enumerate(groups):
        if u["marker"] not in table:
            continue
        r = table[u["marker"]]
        x = pack("BB00003", [(n, inv.normalize(t)) for n, t in u["sections"][0]["paras"]])
        pos = [x.at.index(tuple(map(int, v.split(".")))) for v in r["locations"].split()[:5]]
        i, j = pos[-2:]
        z = balanced(x, pos, 1, "strict")
        at = pos[2] - 1
        tail = x.w[at]
        while at > 0 and x.w[at] in ("و", "ف"):
            at -= 1
        status = "used" if int(r["start"]) in USED else "held"
        c = pair(x, i, j)
        assert c[2] == r["anchors"][3:5] and r["anchors"].startswith("123")
        yield dict(
            unit=u["marker"],
            first=int(r["start"]),
            block=index // 10,
            split=status,
            end=tail,
            lexical=x.w[at],
            predict="54" if tail == "قانتون" else "45",
            centre=z[9],
            positive=int(z[-1] > 0),
            **dict(zip(FIELDS.split(), c)),
        )


FIELDS = "p1 p2 order gap same_p contiguous left right predicted shahada1 shahada2 names1 names2 both both_names"


def external(x, results):
    if x.key == "BB00003":
        return
    ev = [i for i, t in enumerate(x.w) if BASE.get(t) in (4, 5)]
    for n, i in enumerate(ev):
        for a in range(n + 1, len(ev)):
            j = ev[a]
            if j - i > 40:
                break
            if BASE[x.w[i]] != BASE[x.w[j]]:
                results.append(
                    dict(
                        source=panel(x),
                        work=x.key,
                        nearest=int(a == n + 1),
                        **dict(zip(FIELDS.split(), pair(x, i, j))),
                    )
                )


def main(path, school, official):
    rows = list(sections(Path(path)))
    assert len(rows) == 67
    stats = {}
    for subs in ("all", "held"):
        rr = [r for r in rows if subs == "all" or r["split"] == subs]
        obs = {}
        for name in ("end", "lexical", "object", "default", "both", "both_names"):
            trials = []
            for r in rr:
                if name == "object" and not r["predicted"]:
                    continue
                p = dict(
                    end=r["predict"] == "54",
                    lexical=r["lexical"] == "قانتون",
                    object=r["predicted"] == "54",
                    default=r["predicted"] == "54",
                    both=r["both"],
                    both_names=r["both_names"],
                )[name]
                trials.append((r["block"], int(r["order"] == "54"), int(p)))
            obs[name] = evaluate(trials)
        stats[subs] = obs
    outside = []
    for x in chain(works(Path(path)), samples(Path(school)), brl(Path(official))):
        external(x, outside)
    ext = {}
    for a in ("BB", "BH", "SA", "SK", "BRL"):
        rr = [r for r in outside if r["source"] == a and r["nearest"]]
        tp = [r for r in rr if r["predicted"]]
        ext[a] = dict(
            order=Counter(r["order"] for r in rr),
            adjacent=Counter(r["order"] for r in rr if r["contiguous"]),
            complete=len(tp),
            works=len(set(r["work"] for r in tp)),
            correct=sum(r["order"] == r["predicted"] for r in tp),
            predicted54=sum(r["predicted"] == "54" for r in tp),
            nonadjacent=Counter(r["order"] for r in rr if not r["contiguous"]),
            both_closings=Counter(r["order"] for r in rr if r["both"]),
            both_names=Counter(r["order"] for r in rr if r["both_names"]),
        )
    for k, entries in [("last-two.csv", rows), ("other-pairs.csv.gz", outside)]:
        write(k, " ".join(entries[0]), [tuple(r.values()) for r in entries])
    dump("last-two.json", dict(book=stats, external=ext))


if __name__ == "__main__":
    main(*sys.argv[1:])
