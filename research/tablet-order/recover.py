"""Reconstructing adjacencies preserved in two manuscript sources."""

from collections import defaultdict
import sys
import numpy as np
from materials import documents, load, save, family, holm
from witnesses import runs
from volumes import mark, TO, BAGS, V, profile, incidence, dice, collision_groups
from volume_test import metric
from refrain_factor import keys
from language import nearby, packet
from interior import scramble, walk


def groups():
    t = load("witnesses-traces.json.gz")
    out = {
        key: [[x[0] for x in r] for r in b["pin0"]]
        for key, b in t["benchmarks"].items()
    }
    previous = {family(k) for items in out.values() for r in items for k in r}

    def available(v):
        return [
            [p, s, t, k if k and family(k) not in previous else None, n]
            for p, s, t, k, n in v
        ]

    u = t["volumes"]
    pair = runs(available(u["15"]), available(u["26"]), "pin", 0)
    out["15-26"] = [[x[0] for x in r] for r in pair]
    previous.update(family(k) for r in out["15-26"] for k in r)
    out["49-92"] = [[x[0] for x in r] for r in t["additional"]["49-92"]]
    return out, sorted(previous & {family(k) for r in out["49-92"] for k in r})


def scorer(m, den):
    s = m / den
    np.fill_diagonal(s, 0)
    best = s.max(axis=1)
    ties = np.sum(s == best[:, None], axis=1)
    win = np.argmax(s, axis=1)
    win[(best == 0) | (ties != 1)] = -1
    return win, ties, best


def trace(pins, gold, m, den):
    call, ties, best = scorer(m, den)
    good = (call == gold) & (gold >= 0)
    answer = {k: pins[call[i]] for i, k in enumerate(pins) if call[i] != -1}
    correct = {k: pins[gold[i]] for i, k in enumerate(pins) if good[i]}
    paths = [walk(k, correct)[0] for k in pins]
    given = [walk(k, answer)[0] for k in pins]
    n = gold >= 0
    return dict(
        eligible=int(n.sum()),
        correct=int(good.sum()),
        unique=int(((call >= 0) & n).sum()),
        no_choice=int(((best == 0) & n).sum()),
        tie=int(((best != 0) & (ties != 1) & n).sum()),
        longest=max(map(len, paths)),
        steps=correct,
        links=answer,
        chains=[row for row in paths if len(row) >= 6],
        six=[row for row in given if len(row) >= 6],
    )


def setup(D, runs0, criterion):
    all_ids = sorted(k for z in runs0 for k in z)
    assert len(all_ids) == len(set(all_ids))
    words = {k: [v[0] for p in D[k].paragraphs.values() for v in p] for k in all_ids}
    seq = {k: [TO[t] for s in w if (t := mark(s))] for k, w in words.items()}
    pins = [k for k in all_ids if len(seq[k]) >= (1 if criterion == "all" else 2)]
    lookup = {k: i for i, k in enumerate(pins)}
    expected = {k: v for r in runs0 for k, v in zip(r, r[1:])}
    gold = np.array([lookup.get(expected.get(k), -1) for k in pins])
    if criterion == "all":
        tags = incidence([profile(D[k]) for k in pins])
        exact, den = dice(tags, None)
        simple, _ = dice(tags, V)
        other = [{w for w in words[k] if not mark(w)} for k in pins]
        overlaps = np.array([[2 * len(a & b) for b in other] for a in other])
        sizes = np.array(list(map(len, other)))
        reference = trace(
            pins, gold, overlaps, np.maximum(1, sizes[None, :] + sizes[:, None])
        )
    else:
        a = np.array([seq[k][-2:] for k in pins])
        b = np.array([seq[k][:2] for k in pins])

        def score(w, h):
            return (w[:, None, :] == h[None, :, :]).sum(axis=2)

        exact = score(a, b)
        simple = score(V[a], V[b])
        den = np.full_like(exact, 2)
        reference = None
    out = dict(
        works=len(pins),
        spelling=trace(pins, gold, exact, den),
        number=trace(pins, gold, simple, den),
    )
    if reference:
        out["ordinary"] = reference
    correct0 = set(out["spelling"]["steps"])
    correct1 = set(out["number"]["steps"])
    out["gains"] = sorted(correct1 - correct0)
    out["losses"] = sorted(correct0 - correct1)
    cache = {}

    def compute(labels, classes):
        if criterion == "ends":
            m = score(labels[a], labels[b])
        else:
            m = exact.copy()
            for q in classes:
                if q not in cache:
                    c = tags[:, list(q)]
                    count = c.sum(axis=1)
                    use = np.flatnonzero(count > 0)
                    e = c[use]
                    g = count[use]
                    gain = np.minimum(g[:, None], g) - e @ e.T
                    x, y = np.nonzero(gain)
                    cache[q] = (use[x], use[y], gain[x, y])
                ii, jj, value = cache[q]
                m[ii, jj] += value
        return m

    useful = set(t for k in pins for t in seq[k])

    def trials(labels, classes):
        scores = np.zeros(len(labels), dtype=np.int32)
        lookup = {}
        for i, (v, cs) in enumerate(zip(labels, classes)):
            reduced = tuple(
                t for c in cs if len(t := tuple(q for q in c if q in useful)) >= 2
            )
            if reduced not in lookup:
                mat = compute(v, reduced)
                if i == 0:
                    assert np.array_equal(mat, simple)
                pred = scorer(mat, den)[0]
                lookup[reduced] = int(np.sum((pred == gold) & (gold >= 0)))
            scores[i] = lookup[reduced]
        assert scores[0] == len(correct1)
        return scores - len(correct0)

    return out, trials


def offset(d, side, full):
    for p, z in d.paragraphs.items():
        for j, (w, *_) in enumerate(z):
            if mark(w):
                i = j
                if side > 0 and full:
                    while i + 1 < len(z) and mark(z[i + 1][0]):
                        i += 1
                return [d.word(p, i + side), d.word(p, i + 2 * side)]
    return [None, None]


def readings(D, paths):
    observed = set()
    ledger = []
    items = []
    for label, trail in paths:
        for side in [-1, 1]:
            pairs = [offset(D[k], side, label.startswith("49-92")) for k in trail]
            n = next((i for i, (x, y) in enumerate(pairs) if not x), len(trail))
            name = label + "/" + trail[0] + "/" + str(side)
            ledger.append(dict(label=name, path=trail, all=pairs, prefix=n))
            if n < 6:
                continue
            z = [u for u, _ in pairs[:n]]
            key = tuple(tuple(t[:3]) for t in z)
            if key in observed:
                continue
            observed.add(key)
            alt = [u for _, u in pairs[:n]]
            for kind, seq in [
                ("ordered", z),
                ("neighbor" if all(alt) else "reversed", alt if all(alt) else z[::-1]),
                ("shuffled", scramble(z)),
                ("prose", nearby(D, z, len(z))),
            ]:
                items.append((name, kind, seq))
    return ledger, items


def main(src, folder, work):
    D = documents(src, folder)
    data, shared = groups()
    labels = keys(9999, 190032, True) @ BAGS.T
    classes = [collision_groups(z) for z in labels.tolist()]
    result = dict(overlap=shared)
    totals = defaultdict(lambda: np.zeros(len(labels), dtype=np.int32))
    path = []
    for key, parts in data.items():
        r = {"all_works": sum(map(len, parts)), "edges": sum(len(z) - 1 for z in parts)}
        if key == "49-92":
            path.append((key + "/book", parts[0]))
        for kind in ("all", "ends"):
            item, trial = setup(D, parts, kind)
            scores = trial(labels, classes)
            tag = key + "/" + kind
            totals[tag] = scores
            if key in ("19-32", "36-71"):
                totals["pooled/" + kind] += scores
            item["test"] = metric(scores)
            r[kind] = item
            print(
                tag,
                item["works"],
                item["spelling"]["eligible"],
                item["spelling"]["correct"],
                item["number"]["correct"],
                item["number"]["longest"],
                item["test"],
                flush=True,
            )
            for t in item["number"]["chains"]:
                if any(k in item["gains"] for k in t[:-1]):
                    path.append((tag + "/verified", t))
            if key == "49-92":
                for lab in ("spelling", "number"):
                    if kind == "ends" and lab == "spelling":
                        continue
                    path.extend((tag + "/" + lab, t) for t in item[lab]["six"])
        result[key] = r
    result["pooled"] = {
        k: metric(x) for k, x in totals.items() if k.startswith("pooled")
    }
    result["holm"] = holm({k: v["p"] for k, v in result["pooled"].items()})
    ledger, rows = readings(D, path)
    result["read"] = ledger
    result["blind"] = packet(work, "recover", rows, 190033)
    print(result["pooled"], len(rows), flush=True)
    save("recover.json", result)
    save("recover-trials.json.gz", {k: x.tolist() for k, x in totals.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
