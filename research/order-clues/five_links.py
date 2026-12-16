"""Enumerate all equal five-term runs and audit extensions of the two triples."""

from collections import Counter, defaultdict
from itertools import chain, groupby
from bisect import bisect_right
import sys
from circle_text import conjunctions
from stage import read
from balance_score import openiti
from read_streams import family
from intact_spans import save, load
from three_ends import (
    article_word,
    shapes,
    lattice,
    positions,
    versions,
    official,
    LETTER,
    ROOTS,
    close,
)
from number_lookup import write

TARGET = ROOTS + ("قصد", "عبد")
FWD = tuple("ABCDE")
REV = FWD[::-1]
LABELS = dict(zip(TARGET, FWD))
ARMS = {"ABC": 0, "CDE": 2, "EDC": 0, "CBA": 2}
KINDS = ("plain", "waw")


def names(seq):
    return "".join(LABELS[t] for t in seq)


def runs5(m, triples):
    for i, d, r, f in triples:
        s = m.get(i + 3 * d)
        t = m.get(i + 4 * d)
        if s and t:
            ranks = r + (s[0], t[0])
            if len(set(ranks)) == 5:
                yield (i, d, ranks, f + s[1] + t[1])


def spaced(t):
    # Use the position of the lexical word. A separated conjunction
    # contributes to its gap from the previous name.
    v = t.split()
    w = tuple(conjunctions(t).split())
    q = [0]
    acc = []
    for j, x in enumerate(v, 1):
        acc.append(x)
        if "".join(acc) == w[len(q) - 1]:
            if x == "و" and j < len(v):
                continue
            q.append(j)
            acc = []
    assert not acc and len(q) == len(w) + 1
    return w, q[1:], len(v)


def inventory(paths, brl):
    items = chain(read(paths[0]), read(paths[1]), openiti(paths[2]))
    for k, part in groupby(items, key=lambda x: x[0]):
        ps = [0]
        rawpos = []
        ns = []
        w = []
        total = 0
        for _, num, t in part:
            a, q, n = spaced(t)
            ns.append(num)
            rawpos.extend(total + z for z in q)
            total += n
            w.extend(a)
            ps.append(len(w))
        w = tuple(w)
        if k != LETTER:
            yield k, k, w, ps, ns, rawpos
            continue
        for label, v, p in versions(w, ps, ns, brl):
            rr = rawpos
            if label == "published":
                j = ns.index(9)
                a, b = ps[j : j + 2]
                _, q, n = spaced(brl)
                start = rawpos[a - 1]
                delta = start + n - rawpos[b - 1]
                rr = rawpos[:a] + [start + x for x in q] + [z + delta for z in rawpos[b:]]
            assert len(rr) == len(v)
            yield k, label, v, p, ns, rr


def gaps(ii):
    return [j - i for i, j in zip(ii, ii[1:])]


def data_entry(w, ps, ns, raw, ii):
    r = [raw[i] for i in ii]
    return dict(
        at=[i + 1 for i in ii],
        local=positions(ps, ns, ii),
        spaced=r,
        tokens=[w[j] for j in ii],
        gaps=gaps(ii),
        spaced_gaps=gaps(r),
    )


def extensions(w, ps, ns, raw, triples, t):
    result = []
    for i, d, r, f in triples:
        if not (set(r) <= set(TARGET)) or any(i + s * d not in t for s in range(3)):
            continue
        tag = names(r)
        if tag not in ARMS:
            continue
        track = FWD if tag in ("ABC", "CDE") else REV
        a = i - ARMS[tag] * d
        seq = [a + j * d for j in range(5)]
        take = [j for j in seq if 0 <= j < len(w)]
        observed = [LABELS.get(t.get(j), "." if 0 <= j < len(w) else "-") for j in seq]
        first, last = (3, 4) if ARMS[tag] == 0 else (1, 0)
        result.append(
            dict(
                arm=tag,
                d=d,
                anchor=i + 1,
                planned=[q + 1 for q in seq],
                observed="".join(observed),
                one_more=observed[first] == track[first],
                two_more=tuple(observed) == track,
                **data_entry(w, ps, ns, raw, take),
            )
        )
    return result


def near5(w, ps, ns, raw, t, valid):
    # Anchor every possible grid of 5 on an exact first or second slot.
    # Allow a single displacement OR a change to the following gap at one cut.
    near = []
    trials = set()
    for v in t:
        for d in range(1, 21):
            for a in [v, v - d]:
                if (a, d) in trials:
                    continue
                trials.add((a, d))
                ii = [a + h * d for h in range(5)]
                good = [t.get(q) for q in ii]
                exact = {q for q in good if q}
                if len(exact) < 4:
                    continue
                if len(exact) == 5:
                    continue
                (needed,) = set(TARGET) - exact
                for j, z in enumerate(ii):
                    if len({q for h, q in enumerate(good) if h != j and q}) != 4:
                        continue
                    if 0 <= z < len(w):
                        possible = [
                            article_word(needed, fl)
                            for fl in valid
                            if close(w[z], article_word(needed, fl))
                        ]
                        if possible:
                            near.append(
                                dict(
                                    kind="edit",
                                    order=names(good[:j] + [needed] + good[j + 1 :]),
                                    slot=j + 1,
                                    d=d,
                                    possible=possible,
                                    **data_entry(w, ps, ns, raw, ii),
                                )
                            )
                    for e in (-1, 1):
                        jj = ii[:j] + [z + e] + ii[j + 1 :]
                        if t.get(z + e) == needed and min(gaps(jj)) > 0:
                            near.append(
                                dict(
                                    kind="move",
                                    order=names(t[q] for q in jj),
                                    slot=j + 1,
                                    shift=e,
                                    d=d,
                                    **data_entry(w, ps, ns, raw, jj),
                                )
                            )
    for a in t:
        for d in range(1, 21):
            for j in range(1, 5):
                for e in (-1, 1):
                    if d + e <= 0:
                        continue
                    ii = [a + h * d + e * (h >= j) for h in range(5)]
                    if {t.get(q) for q in ii} == set(TARGET):
                        near.append(
                            dict(
                                kind="gap",
                                order=names(t[q] for q in ii),
                                after=j,
                                shift=e,
                                d=d,
                                **data_entry(w, ps, ns, raw, ii),
                            )
                        )
    return near


def examine(w, ps, ns, raw, m, three, five, kind):
    valid = "ba" if kind == "plain" else "bawd"
    t = {i: r for i, (r, f) in m.items() if r in TARGET and f in valid}
    result = dict(
        terms=Counter(names(t.values())), near=[], extensions=[], equal=[], consecutive=[]
    )
    if len(set(t.values())) < 3:
        return result
    result["extensions"] = extensions(w, ps, ns, raw, three, t)
    if len(set(t.values())) < 4:
        return result
    for i, d, rr, flags in five:
        if set(rr) == set(TARGET) and set(flags) <= set(valid):
            ii = [i + j * d for j in range(5)]
            result["equal"].append(
                dict(order=names(rr), d=d, flags=flags, **data_entry(w, ps, ns, raw, ii))
            )
    si = list(t)
    for i in range(len(si) - 4):
        ii = si[i : i + 5]
        if max(gaps(ii)) <= 20 and len({t[q] for q in ii}) == 5:
            result["consecutive"].append(
                dict(order=names(t[q] for q in ii), **data_entry(w, ps, ns, raw, ii))
            )
    # Any hit needs four of the names within a span of 81.
    if any(
        len(set(t[q] for q in si[j : bisect_right(si, a + 81)])) >= 4 for j, a in enumerate(si)
    ):
        result["near"] = near5(w, ps, ns, raw, t, valid)
    return result


def controls():
    assert spaced("يا ورد و يا ليل و نهار") == (
        ("يا", "ورد", "ويا", "ليل", "ونهار"),
        [1, 2, 4, 5, 7],
        7,
    )
    for change in ("gap", "move", "edit", "exact", "space"):
        w = "معروف ثم موصوف ثم محبوب ثم مقصود ثم معبود".split()
        if change == "edit":
            w[6] = "مقصودا"
        if change == "move":
            w[4], w[5] = w[5], w[4]
        if change == "gap":
            w.insert(3, "يا")
        if change == "space":
            w.insert(2, "و")
        w, raw, _ = spaced(" ".join(w))
        m = shapes(w)
        q = list(lattice(m))
        f = list(runs5(m, q))
        r = examine(w, [0, len(w)], [1], raw, m, q, f, "waw")
        if change in ("space", "exact"):
            assert len(r["equal"]) == len(r["consecutive"]) == 1
            assert len(r["extensions"]) == 2 and all(h["two_more"] for h in r["extensions"])
            assert r["equal"][0]["spaced_gaps"] == [2 + int(change == "space"), 2, 2, 2]
            assert not r["near"]
        else:
            assert not r["equal"]
            assert any(s["kind"] == change and s["order"] == "ABCDE" for s in r["near"])


def main(paths, letter, details):
    controls()
    brl = official(letter)
    previous = load("three-ends-details.json.gz")["books"]
    catalogue = {}
    for pin, k, w, ps, ns, raw in inventory(paths, brl):
        m = shapes(w)
        if not m:
            continue
        three = list(lattice(m))
        assert [[i + 1, d, list(r), f] for i, d, r, f in three] == previous.get(k, {}).get(
            "forms", []
        )
        five = list(runs5(m, three))
        if not five and not set(TARGET).intersection(r for r, f in m.values()):
            continue
        part = {tag: examine(w, ps, ns, raw, m, three, five, tag) for tag in KINDS}
        catalogue[k] = dict(
            pin=pin,
            family=family(pin),
            forms=[[i + 1, d, r, f] for i, d, r, f in five],
            local=[positions(ps, ns, [i + j * d for j in range(5)]) for i, d, _, _ in five],
            special=part,
        )
    save(catalogue, details)
    report = {}
    for version in ("inventory", "single_edit", "published"):
        for tag in KINDS:
            n = defaultdict(Counter)
            review = defaultdict(list)
            for key, value in catalogue.items():
                k = value["pin"]
                if k == LETTER and key != version:
                    continue
                group = k[:2]
                n[group]["all5"] += sum(
                    tag == "waw" or set(f) <= set("ab") for _, _, _, f in value["forms"]
                )
                for label, items in value["special"][tag].items():
                    if label == "terms":
                        n[group].update(items)
                        continue
                    n[group][label] += len(items)
                    for v in items:
                        if label == "extensions":
                            n[group]["added1"] += int(v["one_more"])
                            n[group]["added2"] += int(v["two_more"])
                        review[label].append(dict(pin=k, **v))
            report[version + "_" + tag] = dict(counts=n, events=review)
    return report


if __name__ == "__main__":
    write(main(sys.argv[1:4], sys.argv[4], sys.argv[5]), sys.argv[6])
