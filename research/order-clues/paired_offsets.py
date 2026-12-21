"""All equal noun triples and exact, one word or one letter verb comparisons."""

from collections import Counter, defaultdict
import sys
from mirror_verbs import passive, close
from three_ends import lattice, positions, shapes, FLAGS
from read_streams import family
from intact_spans import library, save
from number_lookup import write

KNOWN = {family("BB00003"), family("BH02622")}


def verbs(core, mode):
    forms = ["ي" + core]
    if core[1] == core[2]:
        forms.append("ي" + core[:2])
    return [f + ("ك" if mode == "you" else "") for f in forms]


def propose(parts, z, diff):
    # Positive diff means a longer span in the odd clause.
    a, b = [tuple(t) for j, t in enumerate(parts) if j != z]
    other = tuple(parts[z])
    if a != b:
        return []
    x, y = (other, a) if diff > 0 else (a, other)
    assert len(x) == len(y) + 1
    return [
        dict(operation="extra" if diff > 0 else "missing", token=t, within_gap=i + 1)
        for i, t in enumerate(x)
        if x[:i] + x[i + 1 :] == y
    ]


def report(q, w, ps, ns, anchors, vs, step, bad, typ):
    out = dict(
        kind=typ,
        at=[i + 1 for i in vs],
        local=positions(ps, ns, vs),
        words=[w[i] for i in vs],
        diff=[j - i for j, i in zip(vs, anchors)],
        common=step,
        odd=bad + 1 if bad is not None else None,
        proposal=[],
    )
    if typ == "offset":
        spans = [w[min(i, j) + 1 : max(i, j)] for i, j in zip(anchors, vs)]
        out["proposal"] = propose(spans, bad, abs(out["diff"][bad]) - abs(step))
        out["intervening"] = spans
    if typ == "letter":
        out["one_away"] = [u for u in q[bad] if close(w[vs[bad]], u)]
    return out


def align(w, ps, ns, anchors, gap, core, mode, direction):
    q = [verbs(t, mode) for t in core]
    for d in range(1, gap):
        off = d * direction
        vs = [i + off for i in anchors]
        test = [0 <= j < len(w) and w[j] in pat for j, pat in zip(vs, q)]
        if all(test):
            yield report(q, w, ps, ns, anchors, vs, off, None, "exact")
        if sum(test) < 2:
            continue
        for z in range(3):
            if not all(test[u] for u in range(3) if u != z):
                continue
            if not test[z] and 0 <= vs[z] < len(w) and any(close(w[vs[z]], s) for s in q[z]):
                yield report(q, w, ps, ns, anchors, vs, off, z, "letter")
            for r in [d - 1, d + 1]:
                j = anchors[z] + r * direction
                if not 1 <= r <= gap or j in anchors or not 0 <= j < len(w) or w[j] not in q[z]:
                    continue
                v = vs.copy()
                v[z] = j
                yield report(q, w, ps, ns, anchors, v, off, z, "offset")


def test():
    assert "يحبك" in verbs("حبب", "you")
    assert propose([("a", "b"), ("a", "b"), ("b",)], 2, -1)[0]["token"] == "a"
    assert not propose([("a", "b"), ("z", "b"), ("b",)], 2, -1)
    assert len(propose([("a",), ("a", "a"), ("a",)], 1, 1)) == 2
    for scrambled in (True, False):
        w = "محبوب قد يحب س مقصود قد يقصد س معروف قد يعرف س".split()
        if scrambled:
            w[10] = "يعرفه"
        x = list(align(w, [0, len(w)], [1], [0, 4, 8], 4, ["حبب", "قصد", "عرف"], "bare", 1))
        assert [e["kind"] for e in x] == ["letter" if scrambled else "exact"]
        y = list(
            align(w[::-1], [0, len(w)], [1], [3, 7, 11], 4, ["عرف", "قصد", "حبب"], "bare", -1)
        )
        assert [e["kind"] for e in y] == ["letter" if scrambled else "exact"]


def runs(paths, ledger):
    test()
    detail = []
    total = defaultdict(Counter)
    hits = defaultdict(list)
    for k, w, ps, ns in library(paths):
        m = shapes(w)
        z = dict(m)
        for j, t in enumerate(w):
            if t[-1:] in ("ي", "ا") and len(t) >= 6:
                a, p = passive(t[:-1])
                if a:
                    z[j] = (a, FLAGS[p])
        for mode, marks in (("bare", m), ("you", z)):
            for start, gap, core, prefix in lattice(marks):
                ix = [start + t * gap for t in range(3)]
                item = dict(
                    pin=k,
                    family=family(k),
                    mode=mode,
                    core=core,
                    gap=gap,
                    flags=prefix,
                    at=[i + 1 for i in ix],
                    local=positions(ps, ns, ix),
                    words=[w[i] for i in ix],
                )
                item["tests"] = {}
                for sign, label in ((1, "after"), (-1, "before")):
                    tag = mode + "/" + label + "/" + k[:2]
                    count = total[tag]
                    count["triples"] += 1
                    count["steps"] += sum(
                        0 <= ix[0] + sign * t and ix[-1] + sign * t < len(w)
                        for t in range(1, gap)
                    )
                    alignments = list(align(w, ps, ns, ix, gap, core, mode, sign))
                    item["tests"][label] = alignments
                    for a in alignments:
                        count[a["kind"]] += 1
                        if a["proposal"]:
                            count["forecasts"] += 1
                        hits[tag].append(
                            dict(**{s: t for s, t in item.items() if s != "tests"}, match=a)
                        )
                detail.append(item)
    known = [
        h for h in hits["bare/after/BB"] if h["pin"] == "BB00003" and h["local"][0][0] == 4197
    ]
    assert any(
        c["match"]["diff"] == [5, 5, 4] and c["match"]["proposal"][0]["token"] == "عند"
        for c in known
    )
    for tag, rows in hits.items():
        for typ in ("exact", "offset", "letter", "forecasts"):
            fam = sorted(
                set(
                    t["family"]
                    for t in rows
                    if (
                        bool(t["match"]["proposal"])
                        if typ == "forecasts"
                        else t["match"]["kind"] == typ
                    )
                )
            )
            total[tag][typ + "_families"] = len(fam)
            total[tag][typ + "_held"] = len(set(fam) - KNOWN)
    save(detail, ledger)
    return dict(known=sorted(KNOWN), counts=total, hits=hits)


if __name__ == "__main__":
    write(runs(sys.argv[1:4], sys.argv[4]), sys.argv[5])
