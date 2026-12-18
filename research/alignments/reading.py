"""Source-blind scoring and controls for the value-sorted sentence windows."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import log2
from pathlib import Path
from random import Random
import sys
import numpy as np

from sentences import panels, save
from structures import reference, stats, N
from materials import holm, load
from interior import train
from language import packet

SLOTS = ["first", "middle", "last"]
SCOPES = ["inside", "across"]
MIN = -(10**9)
DIRECTIONS = ["ascending", "descending"]


def positions(u):
    return 0, (len(u.words) - 1) // 2, len(u.words) - 1


def lookup(model, words):
    # One table per slot. Zero is the existing rule for a scarce marginal.
    vocabulary = list(dict.fromkeys(words))
    ids = {w: i for i, w in enumerate(vocabulary)}
    h = np.array([ids[w] for w in words], dtype=np.int32)
    W = np.zeros((len(ids), len(ids)), dtype=np.int32)
    mask = np.array([model.second[w] >= 5 for w in vocabulary])
    for i, x in enumerate(vocabulary):
        a = model.first[x]
        if a >= 5:
            W[i, mask] = round(1_000_000 * max(-6, log2(20 / (a + 20))))
    for x, y in model.pairs:
        if x in ids and y in ids:
            W[ids[x], ids[y]] = model.weight(x, y)
    rng = Random(2412)
    for _ in range(3000):
        x, y = rng.choices(vocabulary, k=2)
        assert W[ids[x], ids[y]] == model.weight(x, y)
    return h, W


@dataclass
class Table:
    work: np.ndarray
    lexical: list
    weights: list


def prepare(units, models):
    work = np.unique([u.work for u in units], return_inverse=True)[1].reshape(-1)
    lexical = []
    weights = []
    for i in range(3):
        words = [u.words[positions(u)[i]] for u in units]
        a, ar = lookup(models["ar"], words)
        b, fa = lookup(models["fa"], words)
        assert np.array_equal(a, b)
        lexical.append(a)
        weights.append((ar, fa))
    return Table(work, lexical, weights)


def score(words, weights):
    best = None
    for matrix in weights:
        v = matrix[words[:, :-1], words[:, 1:]]
        c = np.zeros((len(words), words.shape[1]), np.int32)
        np.cumsum(v, axis=1, out=c[:, 1:])
        left = c[:, 5:-6] - c[:, :-11]
        right = c[:, 11:] - c[:, 5:-6]
        t = np.minimum(6 * left, 5 * right)
        best = t if best is None else np.maximum(best, t)
    return best


def good(z, work, scope):
    distinct = 1 + (np.diff(np.sort(z, axis=1), axis=1) != 0).sum(axis=1)
    enough = (
        np.sum(np.diff(np.sort(work, axis=1), axis=1) != 0, axis=1) >= 2
        if scope == "across"
        else work[:, 0] == work[:, -1]
    )
    return (distinct >= 8) & enough


def maximum(q, words, works, scope):
    # Exact maximum. Try each remaining row's best first, then fall back
    # to evaluating all its contenders. A tied invalid start cannot win.
    if scope == "inside":
        q[works[:, :-11] != works[:, 11:]] = MIN
    hits = np.arange(len(q))
    idx = np.argmax(q, axis=1)
    offset = np.arange(12)
    for _ in range(4):
        col = idx[hits, None] + offset
        ok = good(words[hits[:, None], col], works[hits[:, None], col], scope)
        hits = hits[~ok]
        if not len(hits):
            break
        q[hits, idx[hits]] = MIN
        idx[hits] = np.argmax(q[hits], axis=1)
    if len(hits):
        targets = hits[:, None]
        for part in np.array_split(targets, 1 + len(hits) // 20):
            full = np.arange(q.shape[1])[:, None] + offset
            order = part.ravel()[:, None, None]
            mask = good(
                words[order, full].reshape(-1, 12),
                works[order, full].reshape(-1, 12),
                scope,
            ).reshape(len(part), -1)
            q[part.ravel()] = np.where(mask, q[part.ravel()], MIN)
            idx[part.ravel()] = np.argmax(q[part.ravel()], axis=1)
    return q[np.arange(len(q)), idx], idx


def arrange(values, work, d, scope):
    n = values.shape[1]
    # The panel order is also the tie-break order, reversed as a unit.
    if scope == "across":
        z = np.argsort(values, axis=1, kind="stable")
        return z[:, ::-1] if d else z
    base = np.arange(n)
    unid = np.broadcast_to(
        np.unique(work, return_inverse=True)[1].reshape(-1), values.shape
    )
    pos = np.broadcast_to(-base if d else base, values.shape)
    return np.lexsort((pos, -values if d else values, unid), axis=1)


def evaluate(values, table, keep=False):
    out = np.full((len(values), 2, 2, 3), MIN, dtype=np.int32)
    records = []
    for g, scope in enumerate(SCOPES):
        for d, direction in enumerate(DIRECTIONS):
            order = arrange(values, table.work, d, scope)
            work = table.work[order]
            for i, slot in enumerate(SLOTS):
                words = table.lexical[i][order]
                s = score(words, table.weights[i])
                if keep:
                    full = np.arange(s.shape[1])[:, None] + np.arange(12)
                    mask = good(words[0, full], work[0, full], scope)
                    if scope == "inside":
                        assert np.array_equal(
                            mask, mask & (np.ptp(work[0, full], axis=1) == 0)
                        )
                    check = np.where(mask, s[0], MIN)
                peaks, index = maximum(s, words, work, scope)
                out[:, g, d, i] = peaks
                if keep:
                    j = int(index[0])
                    assert (
                        check.max() == peaks[0]
                        and j == int(check.argmax())
                        and bool(mask.any()) == bool(peaks[0] > MIN)
                    )
                    records.append(
                        dict(
                            scope=scope,
                            slot=slot,
                            direction=direction,
                            eligible=int(mask.sum()),
                            score=int(peaks[0]) if mask.any() else None,
                            ties=int((check == peaks[0]).sum()) if mask.any() else 0,
                            start=j + 1 if mask.any() else None,
                            indices=order[0, j : j + 12].tolist() if mask.any() else [],
                        )
                    )
    return out.max(axis=(2, 3)), records


def picks(routes, mode, scope, slot):
    return max(
        (r for r in routes[mode] if r["scope"] == scope and r["slot"] == slot),
        key=lambda r: r["score"],
    )


def sample(units, record):
    i = SLOTS.index(record["slot"])
    return [units[j].locus(positions(units[j])[i]) for j in record["indices"]]


def paragraph(data, start):
    paras = defaultdict(list)
    for u in data:
        paras[u.anchor].extend(u.locus(i) for i in range(len(u.words)))
    keys = list(paras)
    k = keys.index(start)
    return next(paras[a][:12] for a in keys[k:] + keys[:k] if len(paras[a]) >= 12)


def assess(data, models, part, out, seed, size=N, block=128):
    rows = [u for u in data if not u.earlier]
    table = prepare(rows, models)
    vectors = np.array([u.counts for u in rows], dtype=np.int32)
    assert np.all(np.diff(table.work) >= 0)
    label = [u.label for u in rows]
    modes = {
        "written": np.array([u.total for u in rows]),
        "length": vectors.sum(axis=1),
        "source": np.arange(len(rows)),
    }
    modes["alternate"] = next(reference(size))[1][1] @ vectors.T
    routes = {}
    report = {}
    for mode, v in modes.items():
        maxima, r = evaluate(v.reshape(1, -1), table, True)
        routes[mode] = r
        report[mode] = dict(
            maxima=[x if x > MIN else None for x in maxima.tolist()[0]],
            eligible=[sum(t["eligible"] for t in r if t["scope"] == k) for k in SCOPES],
        )
    examples = []
    anchors = {}
    rng = Random(seed)
    for scope in SCOPES:
        for slot in SLOTS:
            case = f"{part}-{scope}-{slot}"
            z = picks(routes, "written", scope, slot)
            primary = sample(rows, z)
            anchors[case] = dict(loci=[q[:-1] for q in primary], route=z)
            for role, obs in [
                ("written", primary),
                ("shuffle", rng.sample(primary, 12)),
                ("reverse", primary[::-1]),
                ("length", sample(rows, picks(routes, "length", scope, slot))),
                ("alternate", sample(rows, picks(routes, "alternate", scope, slot))),
                ("intact", paragraph(data, primary[0][1])),
            ]:
                examples.append((case, role, obs))
    for name, key in reference(size):
        a = []
        for j in range(0, len(key), block):
            v = key[j : j + block] @ vectors.T
            peaks, _ = evaluate(v, table)
            a.append(peaks)
        m = np.vstack(a)
        assert m[0].tolist() == report["written"]["maxima"]
        assert np.all(m > MIN)
        report[name] = {k: stats(m[:, j]) for j, k in enumerate(SCOPES)}
        print(
            part,
            name,
            {k: (v["observed"], v["p"]) for k, v in report[name].items()},
            flush=True,
        )
    save(
        out / f"{part}-routes.json", dict(labels=label, modes=routes, selected=anchors)
    )
    return report, examples


def corrections(out, info):
    structures = load(out / "structures.json")["written"]
    for part in ("A", "B"):
        results = info[part]
        p = {
            k: d["p"]
            for method in (structures[part], results)
            for k, d in method["matched"].items()
        }
        assert len(p) == 6
        results["holm"] = holm(p)


def main(folder, source, ab, out):
    models, meta = train(source, ab)
    data, _ = panels(folder)
    info = dict(training=meta)
    allrows = []
    for i, part in enumerate(("A", "B")):
        info[part], examples = assess(data[part], models, part, out, 181203 + i)
        allrows.extend(examples)
    info["packet"] = packet(out, "sentences", allrows, 181209)
    dup = Counter(" ".join(x[-1] for x in row) for _, _, row in allrows)
    info["packet"]["multiplicities"] = Counter(dup.values())
    corrections(out, info)
    save(out / "language.json", info)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
