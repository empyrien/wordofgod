"""The one readable backward 176 join and its continuation and controls."""

from collections import defaultdict
from random import Random
from pathlib import Path
import sys
from materials import LEX, documents, save, load, cache, tokens, family, stable
from volumes import official
from read_streams import lang
from prayers import allwords
from language import packet, nearby
from return_probe import PAIRS
from grade import pages

X, Y = PAIRS[1]


def words(d):
    return [w for row in d.paragraphs.values() for w, _, _ in row]


def eligible(d, left):
    edge = list(d.paragraphs.values())[-1 if left else 0]
    return (
        d.code == "ar" or lang(words(d)) == "ar" or lang([t[0] for t in edge]) == "ar"
    )


def options(D):
    begin, end = {}, {}
    for k in sorted(D, key=stable):
        d = D[k]
        if k in (X, Y) or family(k) != k or not k.startswith("BH") or d.marked:
            continue
        w = words(d)
        if len(w) < 4:
            continue

        def article(s):
            return s.startswith("ال") and len(s) > 2

        if all(map(article, w[:4])) and eligible(d, False):
            begin.setdefault(tuple(w[:4]), k)
        if all(map(article, w[-2:])) and eligible(d, True):
            end.setdefault(tuple(w[-4:]), k)
    head = sorted(
        begin.values(),
        key=lambda k: (not all(t in LEX for t in words(D[k])[:4]), stable(k)),
    )
    last = sorted(end.values(), key=stable)
    return head, last


def joins():
    pools = load("volume-links.json.gz")
    pools["archive"] = load("archive-links.json.gz")
    data = load("returns.json")
    items = {}
    for tag, panel in pools.items():
        for r in data[tag]["changes"]:
            if r["change"] != "gain":
                continue
            x, y = r["x"], r["y"]
            frame = {a: b for a, b, *_ in panel[r["book"]]["number"]}
            z = frame.get(y)
            items[x] = dict(
                book=r["book"],
                works=[x, y] + ([z] if z and z != x else []),
                following=z,
                stop=frame.get(z) if z else None,
            )
    return items


def frequencies(src, published):
    desired = [
        ("المبين", "الاقدس"),
        ("بهذا", "الفضل", "المبين"),
        ("الفضل", "المبين", "الاقدس"),
        ("الاقدس", "الامنع", "الاعظم", "الاقدم"),
        ("لتفرح", "بهذا", "الفضل", "المبين"),
        tuple("لتفرح بهذا الفضل المبين الاقدس الامنع الاعظم الاقدم".split()),
    ]
    desired.extend(("الفضل", w) for w in desired[3])
    wanted = defaultdict(list)
    for kw in desired:
        wanted[kw[0]].append(kw)
    counts = {k: {" ".join(w): 0 for w in desired} for k in ("BH", "BB", "DA")}
    hits = defaultdict(list)

    def handle(k, p, w):
        for j, a in enumerate(w):
            if a not in wanted:
                continue
            for q in wanted[a]:
                if tuple(w[j : j + len(q)]) == q:
                    label = " ".join(q)
                    counts[k[:2]][label] += 1
                    hits[label].append([k, p, j + 1])

    for k, p, t in cache(src):
        if k.startswith(("BH", "BB")):
            handle(k, p, tokens(t))
    for k, d in published.items():
        for p, words0 in d.paragraphs.items():
            handle(k, p, [t[0] for t in words0])
    return counts, hits


def main(src, folder, brl, work):
    D = documents(src, folder)
    published = official(brl)
    D.update(published)
    head, last = options(D)
    stats = dict(
        headings=len(head),
        headings_strict=sum(all(t in LEX for t in words(D[k])[:4]) for k in head),
        ends=len(last),
    )
    chains = joins()
    print(stats, chains, flush=True)
    controls = dict(head=head[:4], end=last[:4])
    cases = []
    for k, case in chains.items():
        x, y, *rest = case["works"]
        cases.append((x + "/first", x, y))
        if rest:
            cases.append((x + "/second", y, rest[0]))
    for x, y in (PAIRS[0], PAIRS[0][::-1]):
        cases.append((x + "/prayer", x, y))
    cases.append(("spelling", X, "BH04224"))
    targets = [("front-" + str(j), X, a) for j, a in enumerate(controls["head"])] + [
        ("back-" + str(j), a, Y) for j, a in enumerate(controls["end"])
    ]
    short = []
    long = []
    rng = Random(176457)

    def attach(items, case, label, seq):
        items.append((case, label, seq))

    def full(x, y, before=4, after=4):
        z = allwords(D[x])[-before:] + allwords(D[y])[:after]
        assert len(z) == before + after
        return z

    for label, x, y in cases:
        z = full(x, y)
        attach(short, label, "ordered", z)
        attach(short, label, "shuffled", [z[i - 1] for i in (1, 6, 4, 8, 2, 7, 3, 5)])
        attach(short, label, "prose", nearby(D, z, 8))
    for label, x, y in targets:
        attach(short, label, "alt-head" if x == X else "alt-tail", full(x, y))
    for label, path in chains.items():
        seq = [v for t, u in zip(path["works"], path["works"][1:]) for v in full(t, u)]
        path["loci"] = seq
        if len(seq) > 8:
            attach(long, label + "/two", "two", seq)
            attach(long, label + "/two", "shuffled", rng.sample(seq, len(seq)))
            attach(long, label + "/two", "prose", nearby(D, seq, len(seq)))
    extra = [("focus", X, Y)]
    extra.extend(
        ("heading" + str(j), X, x)
        for j, x in enumerate([x for x in head if D[x].length >= 11][:2])
    )
    extra.extend(
        ("ending" + str(j), x, Y)
        for j, x in enumerate([x for x in last if D[x].length >= 10][:2])
    )
    for lab, x, y in extra:
        seq = full(x, y, 10, 11)
        role = "extended" if lab == "focus" else "heading" if x == X else "ending"
        attach(long, lab, role, seq)
        attach(long, lab, "shuffled", rng.sample(seq, len(seq)))
        attach(long, lab, "prose", nearby(D, seq if x != X else seq[::-1], len(seq)))

    # Similarity of all 5-grams reveals longer verbatim reuse.
    def grams(d):
        w = words(d)
        return set(zip(*(w[j:] for j in range(5))))

    overlap = {k: sorted(grams(D[x]) & grams(D[y])) for k, x, y in cases + targets}
    freq, details = frequencies(src, published)
    c = packet(work, "bounty", short, 176458)
    d = packet(work, "extended", long, 176459)
    pages(Path(work), ["bounty", "extended"], "btest")
    save(
        "bounty.json",
        dict(
            counts=stats,
            chains=chains,
            controls=controls,
            extended=extra,
            short=cases,
            alternatives=targets,
            common_five=overlap,
            occurrences=freq,
            sheets=[c, d],
        ),
    )
    save("bounty-records.json.gz", dict(choices=[head, last], hits=details))
    print("packet", len(short), len(long), freq["BH"])


if __name__ == "__main__":
    main(*sys.argv[1:])
