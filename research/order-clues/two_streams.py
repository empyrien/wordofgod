"""Read changed columns without guessing words. See two-streams-plan.md."""

from collections import Counter, defaultdict
from itertools import permutations
import sys
import numpy as np
from scipy.sparse import csr_matrix

from read_streams import family, lang
from stride_controls import key
from unseen_joins import Network, fit_text, windows, SKIP
from verbs import rows
from matched_language import twelve
from number_lookup import write
from intact_spans import save

N = 8
METHOD = ("down1", "down2", "weave1", "weave2")
SETS = ("BB", "BH", "AB", "IT")
ORDERS = np.array(list(permutations(range(N))), dtype=np.int32)
CHUNK = np.array(
    [[2 * j + i for j in c for i in (0, 1)] for c in permutations(range(4))], dtype=np.int32
)
PARITY = ORDERS[(ORDERS % 2 == np.arange(8) % 2).all(axis=1)]
SWAP = [0, 1, 4, 5, 2, 3, 6, 7]
MASKS = dict(all=ORDERS, together=CHUNK, parity=PARITY)
TOL = 1e-12


def paths_of(cols):
    a = cols[0]
    yield "down1", [a] * N
    if len(cols) > 1:
        b = cols[1]
        yield "down2", [b] * N
        yield "weave1", [a, b] * 4
        yield "weave2", [b, a] * 4


def rules(w):
    for h in range(4, min(12, len(w) // N) + 1):
        for i in range(len(w) - N * h + 1):
            if w[i] != w[i + h] or w[i + 1] != w[i + h + 1]:
                continue
            if any(w[i + j * h : i + j * h + 2] != w[i : i + 2] for j in range(2, N)):
                continue
            a = [w[i + j * h : i + (j + 1) * h] for j in range(N)]
            if len(set(a)) < 6:
                continue
            c = [v for v in range(2, h) if len({r[v] for r in a}) >= 4]
            if c:
                yield i, h, a, c[:2]


def select(paths):
    counts = Counter()
    opts = {}
    for _, k, n, w in rows(*paths):
        for i, h, a, c in rules(w):
            g = family(k)
            t = key("two-streams-1", k, n, i + 1, h)
            counts[k[:2]] += 1
            if g not in opts or t < opts[g][0]:
                nxt = []
                for j in range(i + N * h, min(len(w), i + 2 * N * h), h):
                    if len(w) - j < h or w[j : j + 2] != w[i : i + 2]:
                        break
                    nxt.append(w[j : j + h])
                opts[g] = (t, k, n, i + 1, h, a, c, nxt)
    keep = sorted(opts.values())
    loc = {t[1]: t[2] for t in keep}
    controls = {}
    for _, k, n, w in rows(*paths):
        if k not in loc or n == loc[k]:
            continue
        for i in range(len(w) - 7):
            if len(set(w[i : i + N])) < N:
                continue
            t = key("two-streams-control", k, n, i + 1)
            if k not in controls or t < controls[k][0]:
                controls[k] = (t, n, i + 1, w[i : i + N])
    return keep, counts, controls


def rectangles(paths):
    chosen, eligible, controls = select(paths)
    history, prev12, _ = windows(paths)
    hist = {r["family"]: r["panel"] for r in history}
    union = {}
    ids = list(range(len(chosen)))

    def head(i):
        while ids[i] != i:
            ids[i] = ids[ids[i]]
            i = ids[i]
        return i

    info = []
    private = {}
    for x, (rank, k, n, i, h, a, cols, nxt) in enumerate(chosen):
        keys = twelve(a)
        for v in sorted(keys):
            j = union.setdefault(v, x)
            ix, jx = head(x), head(j)
            ids[max(ix, jx)] = min(ix, jx)
        f = family(k)
        r = dict(
            rank=rank,
            pin=k,
            family=f,
            lang=lang(sum(a, ())),
            n=n,
            pos=i,
            width=h,
            cols=[j + 1 for j in cols],
            prior=hist.get(f),
            prior_12=bool(keys & prev12),
            paths={},
            planted={},
        )
        r["main"] = "down1" if len(cols) == 1 else "weave1"
        primary = dict(paths_of(cols))[r["main"]]
        plant = None
        if k in controls:
            z, cn, ci, cw = controls[k]
            r["control"] = dict(rank=z, n=cn, positions=list(range(ci, ci + N)))
            private[k, "control"] = cw
            plant = [list(row) for row in a]
            for j, col in enumerate(primary):
                plant[j][col] = cw[j]
            assert tuple(row[col] for row, col in zip(plant, primary)) == cw
        for name, cs in paths_of(cols):
            pos = [i + j * h + c for j, c in enumerate(cs)]
            tail = [i + (N + j) * h + c for j, c in zip(range(len(nxt)), cs)]
            r["paths"][name] = dict(
                positions=pos, tail=tail, adjacent=sum(b == a0 + 1 for a0, b in zip(pos, pos[1:]))
            )
            private[k, name] = tuple(row[c] for row, c in zip(a, cs))
            if plant is not None:
                private[k, "plant" + name] = tuple(row[c] for row, c in zip(plant, cs))
        info.append(r)
    for i, r in enumerate(info):
        r["cluster"] = info[head(i)]["family"]
        r["first"] = head(i) == i
    return info, private, eligible, set(union)


def neighbours(a, idx, mask):
    v = a[idx]
    cols = np.setdiff1d(np.unique(v.indices), mask, assume_unique=True)
    return cols, v[:, cols].toarray()


def masked(net, idi):
    # Score every path using an internal square removed from the training graph.
    u = np.unique(idi)
    y, ly = neighbours(net.a, idi, u)
    x, rx = neighbours(net.b, idi, u)
    if not len(x) or not len(y):
        return np.zeros((N, N))
    left = ly / (np.sqrt(np.where(ly.sum(axis=1) > 0, ly.sum(axis=1), 1))[:, None] * net.inc[y])
    right = rx / (np.sqrt(np.where(rx.sum(axis=1) > 0, rx.sum(axis=1), 1))[:, None] * net.out[x])
    if len(x) < len(y):
        return left @ (net.a[x][:, y].T @ right.T)
    return left @ (net.b[y][:, x] @ right.T)


def test():
    rng = np.random.RandomState(189)
    assert (len(ORDERS), len(CHUNK), len(PARITY)) == (40320, 24, 576)
    assert all(np.array_equal(z[0], np.arange(N)) for z in MASKS.values())
    for _ in range(45):
        a = rng.randint(0, 7, (18, 18))
        a[a < 4] = 0
        a[0, :] = a[:, 0] = 0
        nodes = rng.randint(0, 18, N)
        net = Network(csr_matrix(a))
        ref = net.slow(nodes, nodes)
        est = masked(net, nodes)
        assert np.allclose(est, ref, rtol=0, atol=1e-13)
        a[np.ix_(nodes, nodes)] += 11
        assert np.allclose(masked(Network(csr_matrix(a)), nodes), ref, rtol=0, atol=1e-13)
    assert SWAP in CHUNK.tolist()
    assert next(paths_of([2, 5]))[1] == [2] * 8


def model(paths, info, overlap):
    vocab, chunks, stats = fit_text(paths[0], SKIP | {r["family"] for r in info}, overlap)
    x = np.concatenate([a[:-1] for a in chunks])
    y = np.concatenate([a[1:] for a in chunks])
    return (
        vocab,
        Network(
            csr_matrix((np.ones(len(x), dtype=np.int32), (x, y)), shape=(len(vocab) + 1,) * 2)
        ),
        stats,
    )


def measures(vals, at=0):
    k = float(vals[at])
    lower = int(np.count_nonzero(vals < k - TOL))
    above = int(np.count_nonzero(vals > k + TOL))
    return dict(
        rank=(lower + 0.5 * (len(vals) - lower - above)) / len(vals),
        tail=1 - lower / len(vals),
        lower=lower,
        tie=len(vals) - lower - above,
        higher=above,
    )


def ranks(v, out):
    q = np.sort(v)
    return (
        np.searchsorted(q, out - TOL, side="left") + np.searchsorted(q, out + TOL, side="right")
    ) / (2 * len(v))


def calc(net, vocab, w, rng=None):
    ids = np.array([vocab.get(s, 0) for s in w])
    z = masked(net, ids)
    direct = (net.counts[ids][:, ids].toarray() > 0).astype(int)
    t = dict(
        missing=int(np.sum(ids == 0)),
        edges=[float(a) for a in np.diag(z, 1)],
        known=np.diag(direct, 1).tolist(),
    )
    mc = {}
    sc = {}
    mirror = {}
    for group, idx in MASKS.items():
        a, b = idx[:, :-1], idx[:, 1:]
        v = z[a, b].sum(axis=1)
        d = direct[a, b].sum(axis=1)
        if group == "all":
            t["score"] = float(v[0])
        assert abs(t["score"] - v[0]) < TOL
        alt = np.flatnonzero((idx == SWAP).all(axis=1))[0]
        sc[group] = dict(indirect=measures(v), direct=measures(d))
        mirror[group] = dict(indirect=measures(v, alt), direct=measures(d, alt))
        if group == "together":
            opts = [j for j in range(1, len(v)) if j != alt]
            top = max(v[j] for j in opts)
            t["best_other"] = idx[next(j for j in opts if v[j] >= top - TOL)].tolist()
        if rng is not None:
            take = rng.randint(0, len(idx), size=9999)
            mc[group] = ranks(v, v[take])
    t["actual"] = sc
    t["swap"] = mirror
    t["p"] = max(sc[g]["indirect"]["tail"] for g in ("all", "parity"))
    return t, mc


def attest(paths, info, private):
    starts = defaultdict(list)
    for r in info:
        for name, q in r["paths"].items():
            w = private[r["pin"], name]
            q["copy"] = {}
            for i in range(6):
                starts[w[i : i + 3]].append((r["pin"], name, i))
    cache = {r["pin"]: r for r in info}
    for _, k, n, w in rows(*paths):
        for j in range(len(w) - 2):
            for pk, name, i in starts.get(w[j : j + 3], ()):
                src = private[pk, name]
                q = cache[pk]["paths"][name]
                end = 3
                while i + end < N and j + end < len(w) and src[i + end] == w[j + end]:
                    end += 1
                for kind in ("any", "elsewhere" if family(pk) != family(k) else "same"):
                    z = q["copy"].setdefault(kind, dict(length=0, trigram_hits=0))
                    z["trigram_hits"] += 1
                    if end > z["length"]:
                        z.update(length=end, pin=k, n=n, pos=j + 1, start=i + 1)


def summarize(items, field):
    out = {}
    for group in MASKS:
        for score in ("indirect", "direct"):
            qs = [t[field][group][score] for t in items]
            out[group + "_" + score] = dict(
                n=len(qs),
                mean=sum(q["rank"] for q in qs) / len(qs) if qs else None,
                above=sum(q["rank"] > 0.5 for q in qs),
                below=sum(q["rank"] < 0.5 for q in qs),
                all_tied=sum(q["tie"] == len(MASKS[group]) for q in qs),
            )
    return out


def run(paths, path):
    test()
    info, private, eligible, overlap = rectangles(paths)
    vocab, net, stats = model(paths, info, overlap)
    rng = np.random.RandomState(360118)
    sims = defaultdict(lambda: np.zeros(9999))
    obs = Counter()
    tally = Counter()
    for r in info:
        k = r["pin"]
        for name, t in r["paths"].items():
            a, mc = calc(net, vocab, private[k, name], rng if name == r["main"] else None)
            t.update(a)
            for g, sim in mc.items():
                for lab in ["full"] + (["unique"] if r["first"] else []):
                    tag = "/".join((k[:2], lab, g))
                    obs[tag] += t["actual"][g]["indirect"]["rank"]
                    sims[tag] += sim
                    tally[tag] += 1
            if "control" in r:
                if name == r["main"]:
                    r["control"].update(
                        a
                        if private[k, name] == private[k, "control"]
                        else calc(net, vocab, private[k, "control"])[0]
                    )
                    r["planted"][name] = r["control"]["actual"]
                elif private[k, name] == private[k, "plant" + name]:
                    r["planted"][name] = a["actual"]
                else:
                    r["planted"][name] = calc(net, vocab, private[k, "plant" + name])[0]["actual"]
    attest(paths, info, private)
    total = sum(len(r["paths"]) for r in info if r["pin"][:2] in ("BB", "BH"))
    by = {}
    for c in SETS:
        panel = [r for r in info if r["pin"][:2] == c]
        controls = [r for r in panel if "control" in r]
        order = []
        for r in panel:
            for name, t in r["paths"].items():
                if c in ("BB", "BH"):
                    t["adj"] = min(1, t["p"] * total)
                order.append((t["p"], -t["score"], r["pin"], METHOD.index(name), name, t))
        order.sort()
        leaders = []
        seen = set()
        for p, score, k, ix, name, t in order:
            if (
                k not in seen
                and len(seen) < (3 if c in ("BB", "BH") else 1)
                or t.get("adj", 1) <= 0.05
            ):
                leaders.append([k, name])
                seen.add(k)
        best = Counter()
        for r in controls:
            ranks0 = {
                n: max(a[g]["indirect"]["tail"] for g in ("all", "parity"))
                for n, a in r["planted"].items()
            }
            alt = [p for n, p in ranks0.items() if n != r["main"]]
            suggestion = ranks0[r["main"]]
            s = (
                "only"
                if not alt
                else "first"
                if suggestion < min(alt)
                else "tie"
                if suggestion == min(alt)
                else "lower"
            )
            best[s] += 1
        by[c] = dict(
            families=len(panel),
            streams=len(order),
            eligible=eligible[c],
            prior=Counter(r["prior"] or "other" for r in panel),
            prior12=sum(r["prior_12"] for r in panel),
            unique=sum(r["first"] for r in panel),
            two_columns=sum(len(r["cols"]) > 1 for r in panel),
            lang=Counter(r["lang"] for r in panel),
            adjacent=sum(t["adjacent"] for *_, t in order),
            continuation=Counter(len(r["paths"][r["main"]]["tail"]) for r in panel),
            copy=Counter(t["copy"].get("any", {}).get("length", 0) for *_, t in order),
            leading=leaders,
            minimum=min([p for p, *_ in order], default=None),
            controls=len(controls),
            fill=best,
            control_leaders=[r["pin"] for r in controls[:4]],
            summaries={
                a: summarize(t, "actual")
                for a, t in [
                    ("main", [r["paths"][r["main"]] for r in panel]),
                    ("sensitivity", [r["paths"][r["main"]] for r in panel if r["first"]]),
                    ("all", [t for *_, t in order]),
                    ("control", [r["control"] for r in controls]),
                ]
            },
            switched=summarize([r["control"] for r in controls], "swap"),
        )
    agg = {}
    for tag in sorted(sims):
        rate = int(np.count_nonzero(sims[tag] >= obs[tag] - TOL))
        agg[tag] = dict(
            n=tally[tag],
            mean=obs[tag] / tally[tag],
            ge=rate,
            p=(rate + 1) / 10000,
            adj=min(1, 4 * (rate + 1) / 10000) if not tag.endswith("parity") else None,
        )
    save(info, path)
    return dict(
        eligible=eligible, training=stats, principal_readings=total, collections=by, tests=agg
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
