"""All shared-name keys, re-evaluated under each alphabet. See names-plan.md."""

from materials import documents, save, stable, holm, val
from language import fit, quality, packet, nearby, compare
from refrain_factor import keys
from refrain_exact import vector
from collections import defaultdict, Counter
import numpy as np
import sys


def frame_hash(frame):
    return stable("|".join(str(x) for x in frame))


def grouped(D):
    raw = defaultdict(list)
    for k, d in D.items():
        if d.code not in ("Ara", "mixed", "Per"):
            continue
        seen = set()
        for j, r in enumerate(d.runs):
            for side in (1, -1):
                name = r.titles[0 if side > 0 else -1]
                f = ("name", side, d.code, r.pron, name)
                if f not in seen:
                    seen.add(f)
                    if d.at(j, side):
                        raw[f].append((k, j))
                if d.at(j, side):
                    for h in range(len(r.titles)):
                        t = (
                            "frame",
                            side,
                            d.code,
                            r.pron,
                            *r.titles[:h],
                            "-",
                            *r.titles[h + 1 :],
                        )
                        raw[t].append((k, j))
    return {f: xs for f, xs in sorted(raw.items()) if len({k for k, _ in xs}) >= 6}


def literal(items, numbers):
    buckets = defaultdict(list)
    for i, x in enumerate(numbers):
        buckets[x].append(i)
    one = [v[0] for _, v in sorted(buckets.items()) if len(v) == 1]
    freq = Counter(items[i][0] for i in one)
    return [i for i in one if freq[items[i][0]] == 1]


def ranks(D, items, alphabet):
    # All equivalent vectors are merged before sorting. A repeated vector cannot
    # become a unique spelling under any of the trial alphabets, but can block other entries.
    vectors = defaultdict(list)
    for i, (k, j) in enumerate(items):
        vectors[tuple(vector("".join(D[k].runs[j].titles)))].append(i)
    if sum(len(g) == 1 for g in vectors.values()) < 6:
        return
    code = np.array([v[0] for v in vectors.values()], dtype=np.int32)
    unique = np.array([len(v) == 1 for v in vectors.values()])
    values = alphabet @ np.array(list(vectors), dtype=np.int32).T
    avail = np.broadcast_to(unique, values.shape).copy()
    order = np.argsort(values, axis=1, kind="stable")
    nums = np.take_along_axis(values, order, axis=1)
    collide = nums[:, 1:] == nums[:, :-1]
    ok = np.take_along_axis(avail, order, axis=1)
    ok[:, 1:] &= ~collide
    ok[:, :-1] &= ~collide
    np.put_along_axis(avail, order, ok, axis=1)
    same = defaultdict(list)
    for pos, i in enumerate(code):
        same[items[i][0]].append(pos)
    for cols in same.values():
        if len(cols) > 1:
            avail[:, cols] &= avail[:, cols].sum(axis=1, keepdims=True) == 1
    ok = np.take_along_axis(avail, order, axis=1)
    size = ok.sum(axis=1)
    if max(size) < 6:
        return
    out = np.full((len(alphabet), max(size)), -1, dtype=np.int32)
    ii, jj = np.nonzero(ok)
    out[ii, np.cumsum(ok, axis=1)[ii, jj] - 1] = code[order[ii, jj]]
    # Check the vectorized tie rule against a direct implementation.
    counts = np.array(
        [vector("".join(D[k].runs[j].titles)) for k, j in items], dtype=np.int32
    )
    for u in [0, 1, 2, len(out) - 1]:
        assert out[u, : size[u]].tolist() == literal(items, counts @ alphabet[u])
    return out, size


def measure(D, items, side, order, n, models, width=6):
    # Each original occurrence keeps a fixed outside word. No token participates in its rank.
    words = [D[k].at(j, side)[-1] for k, j in items]
    use = np.unique(order[order >= 0])
    scores = np.zeros((2, len(items) + 1, len(items) + 1), dtype=np.int64)
    for z, m in enumerate(models):
        for i in use:
            for j in use:
                scores[z, i, j] = m.weight(words[i], words[j])
    w = scores[:, order[:, :-1], order[:, 1:]]
    assert w.shape == (2, len(order), order.shape[1] - 1)
    a = w[:, :, : width - 1].sum(axis=2).max(axis=0)
    b = w.sum(axis=2).max(axis=0)
    return a, b


def locate(D, items, idx, side):
    return [D[items[i][0]].at(items[i][1], side) for i in idx]


def rule(f):
    return f[0] + ("+" if f[1] > 0 else "-")


def subset(seq):
    # A score tie affects which streams are handed to readers, never their order.
    rank = sorted(seq, key=lambda v: (-v["score"], v["id"]))
    chosen = []
    seen = set()

    def take(test, ls=rank):
        for x in ls:
            if test(x):
                sig = tuple(tuple(y) for y in x["locations"][:6])
                if sig not in seen:
                    seen.add(sig)
                    chosen.append(x["id"])
                return

    for which in ("name+", "name-", "frame+", "frame-"):
        take(lambda x: x["rule"] == which)
    for tag in ("Ara", "Per", "mixed"):
        take(lambda x: x["frame"][2] == tag)
    take(lambda x: True, sorted(seq, key=lambda v: (-len(v["locations"]), v["id"])))
    return chosen


def run(D, models, alphabet, part):
    m = len(alphabet)
    high = np.full(m, -(10**10), dtype=np.int64)
    pooled = np.zeros(m, dtype=np.int64)
    total = np.zeros(m, dtype=np.int64)
    counts = np.zeros(m, dtype=np.int32)
    frames = grouped(D)
    saved = []
    for f, items in frames.items():
        ans = ranks(D, items, alphabet)
        if ans is None:
            continue
        order, n = ans
        score, full = measure(D, items, f[1], order, n, models)
        hit = n >= 6
        high[hit] = np.maximum(high[hit], score[hit])
        pooled[hit] += full[hit]
        total[hit] += n[hit] - 1
        counts += hit
        if not hit[0]:
            continue
        idx = order[0, : n[0]].tolist()
        q = locate(D, items, idx, f[1])
        assert len(set(x[0] for x in q)) == len(q)
        assert int(score[0]) == quality(models, [x[-1] for x in q[:6]]) and int(
            full[0]
        ) == quality(models, [x[-1] for x in q])
        values = [sum(map(val, D[k].runs[j].titles)) for k, j in items]
        assert idx == literal(items, values)
        altrow = next(
            (j for j in range(1, m) if n[j] >= 6 and order[j, :6].tolist() != idx[:6]),
            None,
        )
        saved.append(
            dict(
                frame=f,
                id=frame_hash(f),
                rule=rule(f),
                occurrences=[[k, j + 1, v] for (k, j), v in zip(items, values)],
                selected=[i + 1 for i in idx],
                locations=[x[:-1] for x in q],
                score=int(score[0]),
                full=int(full[0]),
                first_alt=[altrow, [int(i) + 1 for i in order[altrow, :6]]]
                if altrow
                else None,
                across_gaps=sum(
                    any(values[i] < v < values[j] for v in values)
                    for i, j in zip(idx, idx[1:])
                ),
            )
        )
    assert np.all(total > 0)
    top = int((high >= high[0]).sum())
    mean = int((pooled * total[0] >= pooled[0] * total).sum())
    summary = dict(
        part=part,
        examined=len(frames),
        eligible=len(saved),
        groups=Counter(f"{x['rule']}/{x['frame'][2]}" for x in saved),
        twelve=sum(len(x["selected"]) >= 12 for x in saved),
        longest=max(len(x["selected"]) for x in saved),
        top=dict(score=int(high[0]), rank=top, p=top / m),
        mean=dict(
            numerator=int(pooled[0]), denominator=int(total[0]), rank=mean, p=mean / m
        ),
        null_groups=[
            int(min(counts[1:])),
            float(counts[1:].mean()),
            int(max(counts[1:])),
        ],
        mean_null=float(np.mean(pooled[1:] / total[1:])),
        top_null=float(np.mean(high[1:])),
    )
    chosen = subset(saved)
    save(
        f"names-{part}-trials.json.gz",
        np.column_stack([high, pooled, total, counts]).tolist(),
    )
    save(f"names-{part}-locations.json.gz", saved)
    return summary, saved, chosen


def cases(D, saved, chosen, models):
    examples = []
    stats = {}
    for z, key in enumerate(chosen):
        c = next(x for x in saved if x["id"] == key)
        side = c["frame"][1]
        items = [(k, j - 1) for k, j, v in c["occurrences"]]
        idx = [i - 1 for i in c["selected"]]
        words = locate(D, items, idx, side)
        base = words[:6]
        order = [base[i - 1] for i in (3, 1, 5, 2, 6, 4)]
        next_to = [
            D[k].at(j, side * 2) or D[k].at(j, -side)
            for k, j in (items[i] for i in idx[:6])
        ]
        fallback = None
        if not all(next_to):
            if c["first_alt"]:
                fallback = c["first_alt"][0]
                next_to = locate(D, items, [i - 1 for i in c["first_alt"][1]], side)
            else:
                other = min(
                    (v for v in saved if v["rule"] == c["rule"] and v["id"] != key),
                    key=lambda v: abs(int(v["id"], 16) - int(key, 16)),
                )
                fallback = other["id"]
                next_to = [
                    D[k].word(p, j - 1) for k, p, j, _, _ in other["locations"][:6]
                ]
        intact = nearby(D, base, 6)
        stats[key] = dict(
            same=compare(models, [x[-1] for x in base]),
            fallback=fallback,
            span=len(words),
        )
        for name, loc in zip(
            ["ordered", "shuffled", "neighbor", "prose"], [base, order, next_to, intact]
        ):
            examples.append((key, name, loc))
    return stats, examples


def main(src, absource, folder, work):
    models, training = fit(src, absource, folder)
    alphabet = keys(9999, 181216, True)
    output = {
        "training": training,
        "columns": [
            "maximum first six",
            "sum over full streams",
            "joins",
            "eligible groups",
        ],
    }
    p = {}
    for i, part in enumerate(["explore", "reserve"]):
        D = documents(src, folder, {part})
        res, path, chosen = run(D, models, alphabet, part)
        stats, examples = cases(D, path, chosen, models)
        res["cases"] = stats
        res["blind"] = packet(work, part, examples, 181290 + i)
        output[part] = res
        for k in ("top", "mean"):
            p[part + "/" + k] = res[k]["p"]
        print(
            part,
            res["examined"],
            res["eligible"],
            res["longest"],
            res["top"],
            res["mean"],
            len(examples),
            flush=True,
        )
    output["holm"] = holm(p)
    save("names.json", output)


if __name__ == "__main__":
    main(*sys.argv[1:])
