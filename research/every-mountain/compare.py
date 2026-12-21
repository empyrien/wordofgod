"""Compare each short and long Qur'anic phrase in the original-language inventory."""

from collections import defaultdict, Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / d) for d in ("changed-word-reading", "the-two-bows")]
import text as letters  # noqa: E402
from order import c, commentary, FAMILY  # noqa: E402

QSHA = "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
OLD = {"2:260", "59:21"}
TAGS = ("BB", "QA", "BH", "AB")
MODES = ("written", "reduced")


@lru_cache(maxsize=65536)
def smaller(w, q):
    return letters.reduce(w, q)


def tokens(s):
    return tuple(letters.LETTERS.findall(letters.bare(s)))


def pairs(seq):
    return zip(seq, seq[1:])


def sources(path):
    assert sha256(path.read_bytes()).hexdigest() == QSHA
    verses = {
        str(s["id"]) + ":" + str(v["id"]): tokens(v["text"])
        for s in json.loads(path.read_text(encoding="utf8"))
        for v in s["verses"]
    }
    assert len(verses) == 6236
    reverse = {m: defaultdict(list) for m in MODES}
    triples = defaultdict(list)
    for ref, t in verses.items():
        for pos, ab in enumerate(pairs(t)):
            reverse["written"][ab].append((ref, pos))
            reverse["reduced"][tuple(smaller(w, True) for w in ab)].append((ref, pos))
        for pos in range(len(t) - 2):
            triples[t[pos : pos + 3]].append((ref, pos))
    rows = {}
    cues = defaultdict(dict)
    for tri, where in triples.items():
        if len(where) != 1 or min(map(len, tri)) < 2:
            continue
        short = (tri[0], tri[2])
        before = reverse["written"].get(short, ())
        if len(before) != 1:
            continue
        sr, s = before[0]
        lr, pos_long = where[0]
        if sr == lr:
            continue
        no = len(rows) + 1
        rows[tri] = dict(
            no=no,
            short=sr,
            a=s + 1,
            long=lr,
            b=pos_long + 1,
            known=int(bool({sr, lr} & OLD)),
            phrase=" ".join(tri),
        )
        for kind, ref, idx, n in [("short", sr, s, 2), ("long", lr, pos_long, 3)]:
            for pos, wd in enumerate(pairs(verses[ref])):
                if pos + 1 >= idx and pos < idx + n:
                    continue
                side = "before" if pos < idx else "after"
                reduced = tuple(smaller(w, True) for w in wd)
                if min(map(len, reduced)) < 2 or sum(map(len, reduced)) < 7:
                    continue
                for m, form in zip(MODES, (wd, reduced)):
                    if len(reverse[m][form]) == 1:
                        cues[no, side, m][form] = (kind, ref, pos + 1, " ".join(wd))
    return rows, cues


def documents(base):
    # Use the original paragraph strings for exactly the same letter filter in every set.
    for k, _, raw in c.inv.records(base):
        if FAMILY[k] == k:
            yield k, raw
    catalog = commentary.ab_catalog(base)
    seen = set()
    for tar in c.inv.SNAPSHOT["sha256"]:
        if not tar.startswith("original-"):
            continue
        for f, raw in c.inv.contents(base, tar):
            k = f.removesuffix(".txt")
            if k in catalog:
                if k in seen:
                    raise ValueError(k)
                seen.add(k)
                yield k, raw


def windows(t, i, no, cues):
    for j in range(max(0, i - 38), min(len(t) - 1, i + 3 + 38 - 1)):
        if j + 1 < i:
            side = "before"
            radius = i - j
        elif j >= i + 3:
            side = "after"
            radius = j + 1 - (i + 2)
        else:
            continue
        v = t[j : j + 2]
        for m in MODES:
            candidate = v if m == "written" else tuple(smaller(w, False) for w in v)
            hit = cues.get((no, side, m), {}).get(candidate)
            if hit:
                kind, ref, at, source = hit
                yield dict(
                    mode=m,
                    from_verse=kind,
                    ref=ref,
                    at=at,
                    side=side,
                    radius=radius,
                    j=j + 1,
                    source=source,
                    reading=" ".join(v),
                )


def scope(k):
    yield k[:2]
    if k == "BB00002":
        yield "QA"


def investigate(base, rows, cues):
    pop = defaultdict(Counter)
    hits = []
    support = []
    for k, raw in documents(base):
        pars = c.inv.paragraphs(raw)
        for corp in scope(k):
            pop[corp]["works"] += 1
            pop[corp]["paragraphs"] += len(pars)
        for p, par in enumerate(pars, 1):
            t = tokens(par)
            for corp in scope(k):
                pop[corp]["words"] += len(t)
            for i in range(len(t) - 2):
                tri = t[i : i + 3]
                item = rows.get(tri)
                if not item:
                    continue
                row = dict(pin=k, p=p, i=i + 1, **item)
                hits.append(row)
                for match in windows(t, i, item["no"], cues):
                    support.append(dict(**row, **match))

    def key(r):
        return r["pin"], r["p"], r["i"]

    return dict(pop), sorted(hits, key=key), sorted(support, key=key)


def describe(hits, support):
    counts = []
    common = []

    def key(r):
        return r["pin"], r["p"], r["i"]

    for label, kind in [("starting", 1), ("other", 0)]:
        for w in (19, 38):
            for m in MODES:
                shared = defaultdict(lambda: defaultdict(set))
                for corp in TAGS:
                    items = [
                        r
                        for r in hits
                        if r["known"] == kind and corp in scope(r["pin"])
                    ]
                    s = [
                        r
                        for r in support
                        if r["known"] == kind
                        and corp in scope(r["pin"])
                        and r["mode"] == m
                        and r["radius"] <= w
                    ]
                    sets = {
                        which: {key(r) for r in s if r["from_verse"] == which}
                        for which in ("short", "long")
                    }
                    counts.append(
                        dict(
                            sample=label,
                            w=w,
                            mode=m,
                            corpus=corp,
                            n=len(items),
                            types=len({r["no"] for r in items}),
                            works=len({r["pin"] for r in items}),
                            paragraphs=len({key(r)[:2] for r in items}),
                            short=len(sets["short"]),
                            long=len(sets["long"]),
                            both=len(sets["short"] & sets["long"]),
                        )
                    )
                    for r in s:
                        shared[
                            r["no"], r["from_verse"], r["source"], r["ref"], r["at"]
                        ][corp].add(key(r))
                for (no, which, source, ref, at), sets in sorted(shared.items()):
                    if sets.get("BB") and sets.get("BH"):
                        common.append(
                            dict(
                                sample=label,
                                w=w,
                                mode=m,
                                no=no,
                                from_verse=which,
                                source=source,
                                ref=ref,
                                at=at,
                                **{k: len(sets[k]) for k in TAGS},
                            )
                        )
    return counts, common


def main(base, qs, out):
    out.mkdir(parents=True, exist_ok=True)
    rows, cues = sources(qs)
    pop, hits, support = investigate(base, rows, cues)
    totals, shared = describe(hits, support)
    c.write(out / "source-pairs.csv", list(rows.values()))
    c.save(out / "coverage.json", pop)
    c.write(out / "locations.csv", hits)
    c.write(out / "support.csv", support)
    c.write(out / "counts.csv", totals)
    c.write(out / "shared.csv", shared)
    print(
        len(rows),
        "source pairs;",
        len(hits),
        "locations;",
        len(support),
        "pieces of support including both spelling rules.",
    )
    return rows, hits, support, totals, shared


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
