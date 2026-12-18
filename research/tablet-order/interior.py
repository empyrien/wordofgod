"""Language-specific walks away from the edges. See interior-plan.md."""

from collections import Counter
from itertools import permutations
from pathlib import Path
import sys
import numpy as np
from materials import START, cache, documents, holm, family, save, stable, tokens
from volumes import V, mark, incidence, collision_groups
from read_streams import lang, Pairs
from language import packet, nearby
from grade import pages


def train(src, ab):
    models = {k: Pairs() for k in ("ar", "fa")}
    seen = set()
    n = Counter()
    for f, is_ab in [(src, False), (ab, True)]:
        for k, _, raw in cache(f, is_ab):
            if not k.startswith(("AB", "BB")) or family(k) != k:
                continue
            w = tokens(raw)
            if len(w) < 12:
                continue
            tag = lang(w)
            if tag not in models:
                continue
            h = stable(" ".join(w))
            if h in seen:
                continue
            seen.add(h)
            models[tag].add(w)
            n[k[:2] + "." + tag] += len(w)
    return models, dict(
        tokens=n, paragraphs=len(seen), pairs={k: m.total for k, m in models.items()}
    )


def inner(d, tag, recognize=mark):
    before = 0
    picks = []
    for p, row in d.paragraphs.items():
        words = [x[0] for x in row]
        m = len(words)
        if m >= 12 and lang(words) == tag:
            picks.extend(
                (p, j, t, before)
                for j, w in enumerate(words)
                if 10 <= before + j < d.length - 10 and (t := recognize(w))
            )
        before += m
    if len({t for _, _, t, _ in picks}) < 2:
        return
    p, j, _, start = picks[0]
    row = d.paragraphs[p]
    left = right = j
    while left > 0 and recognize(row[left - 1][0]):
        left -= 1
    if left > 0 and row[left - 1][0] in START:
        left -= 1
    while right + 1 < len(row) and recognize(row[right + 1][0]):
        right += 1

    def point(pos):
        return d.word(p, pos) if 10 <= start + pos < d.length - 10 else None

    return dict(
        pin=d.k,
        titles=sorted(set(t for _, _, t, _ in picks)),
        first=[p, j + 1],
        run=[left + 1, right + 1],
        pre=[point(left - 1), point(left - 2)],
        post=[point(right + 1), point(right + 2)],
    )


def signatures(P, values):
    # Thermometer columns ensure the dot product counts min for each class.
    if values is None:
        return P.astype(np.float32)
    columns = []
    for cl in collision_groups(values, True):
        y = P[:, cl].sum(axis=1)
        for z in range(1, len(cl) + 1):
            columns.append(y >= z)
    return np.column_stack(columns).astype(np.float32)


def choose(rows, values, make_matrix=incidence):
    p = make_matrix(rows)
    cnt = p.sum(axis=1)
    cols = signatures(p, values)
    assert np.array_equal(cols.sum(1), cnt)
    out = {}
    detail = {}
    count = Counter()
    for i in range(0, len(rows), 200):
        e = min(i + 200, len(rows))
        scores = (cols[i:e] @ cols.T).astype(np.float64)
        den = cnt[None, :] + cnt[i:e, None]
        scores *= 2
        scores /= den
        scores[np.arange(e - i), np.arange(i, e)] = 0
        best = np.max(scores, axis=1)
        for n, b in enumerate(best):
            k = rows[n + i]["pin"]
            ids = np.flatnonzero(scores[n] == b) if b > 0 else []
            rank = "none" if not len(ids) else "tie" if len(ids) > 1 else "unique"
            count[rank] += 1
            if len(ids) == 1:
                out[k] = rows[ids[0]]["pin"]
            detail[k] = [round(float(b), 10), [rows[j]["pin"] for j in ids]]
    return out, detail, count


def walk(first, edges):
    z = []
    p = first
    while p is not None and p not in z:
        z.append(p)
        p = edges.get(p)
    return z, p


def order_test(cases, model):
    if not cases:
        return None, None
    perms = np.array(list(permutations(range(6))))
    # The same position permutation is applied to every six-step reading.
    scores = np.zeros((len(cases), 720), dtype=np.int64)
    for i, z in enumerate(cases):
        words = [x[-1] for x in z[:6]]
        vals = np.array(
            [[model.weight(x, y) for y in words] for x in words], dtype=np.int64
        )
        scores[i] = vals[perms[:, :-1], perms[:, 1:]].sum(axis=1)
    out = dict(n=len(cases))
    table = {}
    for key, data, n in [
        ("mean", scores.sum(axis=0), len(cases)),
        ("maximum", scores.max(axis=0), 1),
    ]:
        out[key] = dict(
            score=float(data[0] / 5e6 / n),
            ties=int(sum(data == data[0])),
            p=float(np.mean(data >= data[0])),
            mean=float(np.mean(data) / 5e6 / n),
        )
        table[key] = data.tolist()
    return out, table


def read(rows, edges, side):
    book = {r["pin"]: r for r in rows}
    out = {}
    for k in book:
        trail, stop = walk(k, edges)
        sequence = []
        controls = []
        for pin in trail:
            first, other = book[pin][side]
            if not first:
                break
            sequence.append(first)
            controls.append(other)
        out[k] = dict(all=trail, stop=stop, seq=sequence, alt=controls)
    return out


def scramble(seq):
    j = 0
    y = []
    while j + 6 <= len(seq):
        y.extend(seq[j + i - 1] for i in (3, 1, 5, 2, 6, 4))
        j += 6
    return y + seq[j:][::-1]


def samples(D, lists, tag, side, seen):
    used = set()
    chosen = []
    rows = []
    for k, v in sorted(
        lists.items(),
        key=lambda kv: (-len(kv[1]["seq"]), stable("/".join(kv[1]["all"]))),
    ):
        if len(chosen) == 3:
            break
        trail = v["all"][:6]
        if set(trail) & used:
            continue
        z = v["seq"][:12]
        key = tuple(tuple(x[:-1]) for x in z)
        used.update(trail)
        chosen.append(dict(first=k, length=len(v["seq"]), duplicate=key in seen))
        if key in seen:
            continue
        seen.add(key)
        neighbors = v["alt"][: len(z)]
        role = "neighbor"
        if not all(neighbors):
            neighbors = z[::-1]
            role = "reversed"
        assert len(z) == len(neighbors) >= 6
        for lab, seq in [
            ("ordered", z),
            (role, neighbors),
            ("shuffled", scramble(z)),
            ("prose", nearby(D, z, len(z))),
        ]:
            rows.append((tag + "/" + side + "/" + k, lab, seq))
    return chosen, rows


def main(src, folder, ab, work):
    D = documents(src, folder, {"explore", "reserve", "train"})
    models, stats = train(src, ab)
    result = dict(train=stats, works=len(D))
    print(stats, flush=True)
    blind = []
    ledger = {}
    trials = {}
    pvalues = {}
    seen = set()
    for tag in ("fa", "ar"):
        group = [q for k in sorted(D) if (q := inner(D[k], tag))]
        print(tag, len(group), flush=True)
        res = dict(eligible=len(group))
        data = dict(records=group)
        edges = {}
        for k, values in [("literal", None), ("number", V)]:
            edges[k], data[k], res[k] = choose(group, values)
        res["numerical_changes"] = sum(
            edges["literal"].get(k) != v for k, v in edges["number"].items()
        )
        for side in ("pre", "post"):
            s = {}
            paths = {k: read(group, v, side) for k, v in edges.items()}
            for k, items in paths.items():
                s[k] = dict(
                    longest=max(len(v["all"]) for v in items.values()),
                    prefix=Counter(len(v["seq"]) for v in items.values()),
                )
            paths["changed"] = {
                k: v
                for k, v in paths["number"].items()
                if v["all"][:6] != paths["literal"][k]["all"][:6]
            }
            s["changed"] = {}
            for k in ("changed", "number", "literal"):
                items = paths[k]
                good = {x: d for x, d in items.items() if len(d["seq"]) >= 6}
                a = tag + "/" + side + "/" + k
                out, table = order_test([w["seq"] for w in good.values()], models[tag])
                trials[a] = table
                if k == "changed":
                    for measure in ("mean", "maximum"):
                        pvalues[a + "/" + measure] = (
                            1.0 if not out else out[measure]["p"]
                        )
                chosen, rows = samples(D, good, tag, side + "/" + k, seen)
                blind.extend(rows)
                s[k].update(complete=len(good), selected=chosen, test=out)
                data[side + "/" + k] = {z: w for z, w in good.items()}
                print(a, len(good), chosen, flush=True)
            res[side] = s
        result[tag] = res
        ledger[tag] = data
    result["holm"] = holm(pvalues)
    result["blind"] = packet(work, "interior", blind, 177005)
    save("interior.json", result)
    save("interior-trials.json.gz", trials)
    save("interior-records.json.gz", ledger)
    pages(Path(work), ["return176", "interior"], "interior-blind")
    print(len(blind), result["holm"])


if __name__ == "__main__":
    main(*sys.argv[1:])
