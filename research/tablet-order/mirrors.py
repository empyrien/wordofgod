"""Test the two reversed prayer headings without the motivating pair."""

from materials import LEX, documents, catalog, load, save, val, holm, family
from refrain_factor import keys
from refrain_exact import vector
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import re
import sys

BOOKS = ["NFR", "ADM1", "ADM2", "ADM3", "PMP"]
SEED = ["BH09398", "BH09961"]
SKIP = set(map(family, SEED))


def editions(folder):
    slots = {b: defaultdict(list) for b in BOOKS}
    for k, x in catalog(Path(folder)).items():
        if not k.startswith("BH"):
            continue
        fields = re.sub("<[^>]+>", "", x["Publications"] + "," + x["Translations"])
        for item in fields.split(","):
            m = re.fullmatch(
                r"(NFR|ADM[123]|PMP)[.#]([0-9]{3})([ab]?)(x?)(?: p\.\d+(x?))?",
                item.strip(),
            )
            if not m:
                continue
            book, num, side, partial, part = m.groups()
            slot = num + side
            slots[book][slot].append((k, bool(partial or part)))
    out = {}
    for book, rows in slots.items():
        if book != "NFR":
            for i in range(1, 1 + max(map(int, rows))):
                rows.setdefault(f"{i:03}", [])
        out[book] = dict(sorted(rows.items()))
    assert [len(v) for v in out.values()] == [143, 83, 119, 151, 184]
    assert out["NFR"]["209"] == [(SEED[0], False)] and out["NFR"]["210"] == [
        (SEED[1], False)
    ]
    return out


def inclusion(D, raw, disjoint):
    used = set(SKIP)
    books = {}
    for book, rows in raw.items():
        keep = {}
        for page, v in rows.items():
            k = v[0][0] if len(v) == 1 and not v[0][1] else None
            if (
                k not in D
                or D[k].marked
                or family(k) in SKIP
                or (disjoint and family(k) in used)
            ):
                k = None
            if k:
                used.add(family(k))
            keep[page] = k
        books[book] = keep
        if disjoint and book == "NFR":
            used.update(family(k) for q in rows.values() for k, _ in q)
    return books


def names(d, broad=False):
    p = sorted(d.paragraphs)
    if len(p) < 2:
        return None, None
    top = [x[0] for x in d.paragraphs[p[0]]]
    end = [x[0] for x in d.paragraphs[p[-1]]]

    def ok(w):
        return (w.startswith("ال") and len(w) > 2 and val(w) > 0) if broad else w in LEX

    if not (
        3 <= len(top) <= 12
        and (top[0] == "هو" or top[0].startswith("بسم"))
        and top[-2] != top[-1]
        and all(map(ok, top[-2:]))
    ):
        return None, None
    return tuple(top[-2:]), (
        tuple(end[-2:]) if len(end) >= 2 and all(map(ok, end[-2:])) else None
    )


def profile(D, broad=False):
    return {
        k: (a, b)
        for k, d in D.items()
        if (a := names(d, broad)[0])
        for b in [names(d, broad)[1]]
    }


def non_anagram(x, y):
    return not np.array_equal(vector(x), vector(y))


def same(x, y):
    return val(x) == val(y) and non_anagram(x, y)


def pairs(S, k, q):
    a, b = S[k]
    c, d = S[q]
    mirror = a == c[::-1]
    numeric = bool(d and same(a[0], d[0]))
    return (mirror, mirror and numeric, numeric)


def metric(y):
    return dict(
        observed=int(y[0]),
        mean=float(np.mean(y[1:])),
        p=float(np.mean(y >= y[0])),
        ties=int(sum(y[1:] == y[0])),
        max=int(max(y[1:])),
    )


def mix(groups, n, size, rng):
    out = np.tile(np.arange(size, dtype=np.int32), (n, 1))
    for g in groups.values():
        if len(g) > 1:
            out[1:, g] = rng.permuted(out[1:, g], axis=1)
    return out


def model(words):
    wx = sorted(set(words))
    code = {w: i for i, w in enumerate(wx)}
    v = np.array([vector(w) for w in wx], dtype=np.int32).reshape(-1, 28)
    if wx:
        _, bag = np.unique(v, axis=0, return_inverse=True)
    else:
        bag = np.array([], dtype=int)
    return code, v, np.append(bag, -1)


def adjacent(D, S, books, alph, rng):
    n = len(alph)
    total = np.zeros((n, 3), dtype=np.int32)
    shuffled = np.zeros((n, 2), dtype=np.int32)
    allstats = {}
    for book, rows in books.items():
        ids = [k for k in rows.values() if k in S]
        order = list(rows.items())
        tests = [
            (k, q)
            for (_, k), (_, q) in zip(order, order[1:])
            if k in S and q in S and family(k) != family(q)
        ]
        cues = []
        records = dict(
            works=sum(bool(k) for k in rows.values()),
            headings=len(ids),
            pairs=len(tests),
            with_close=sum(bool(S[q][1]) for _, q in tests),
        )
        y = np.zeros_like(total)
        u = np.zeros_like(shuffled)
        if tests:
            code, v, bag = model(w for k in ids for t in S[k] if t for w in t)
            score = alph @ v.T
            score = np.pad(score, ((0, 0), (0, 1)), constant_values=-1)
            a, b, z = np.array(
                [
                    (
                        code[S[k][0][0]],
                        code[S[k][0][1]],
                        code[S[k][1][0]] if S[k][1] else -1,
                    )
                    for k in ids
                ]
            ).T
            group = defaultdict(list)
            for i, k in enumerate(ids):
                group[D[k].code].append(i)
            chosen = mix(group, n, len(ids), rng)
            for k, q in tests:
                i, j = ids.index(k), ids.index(q)
                s, t = chosen[:, i], chosen[:, j]
                m = (a[s] == b[t]) & (b[s] == a[t])
                f = (score[0, a[s]] == score[0, z[t]]) & (bag[a[s]] != bag[z[t]])
                w = (score[:, a[i]] == score[:, z[j]]) & (bag[a[i]] != bag[z[j]])
                assert tuple([bool(m[0]), bool((m & f)[0]), bool(f[0])]) == pairs(
                    S, k, q
                )
                assert bool(w[0]) == bool(f[0])
                if m[0] or f[0]:
                    cues.append([k, q, *pairs(S, k, q)])
                y[:, 0] += m
                y[:, 1] += m & f
                y[:, 2] += f
                u[:, 0] += w & m[0]
                u[:, 1] += w
        allstats[book] = dict(
            count=records,
            examples=cues,
            observed=y[0].tolist(),
            average=y[1:].mean(axis=0).tolist(),
        )
        total += y
        shuffled += u
    return dict(
        books=allstats,
        permuted={k: metric(v) for k, v in zip(["mirror", "both", "number"], total.T)},
        numbers={k: metric(v) for k, v in zip(["both", "number"], shuffled.T)},
    ), np.column_stack([total, shuffled])


def internal(D, S, pool, alph, rng):
    ids = [k for k in sorted(pool) if k in S and S[k][1]]
    code, v, bag = model(w for k in ids for r in S[k] for w in r)
    nums = alph @ v.T
    group = defaultdict(list)
    for i, k in enumerate(ids):
        group[D[k].code, D[k].letters.bit_length()].append(i)
    u = mix(group, len(alph), len(ids), rng)
    start = np.array([code[S[k][0][1]] for k in ids])
    end = np.array([code[S[k][1][0]] for k in ids])
    before = np.zeros(len(alph), dtype=np.int32)
    after = before.copy()
    examples = []
    for i, k in enumerate(ids):
        a, b = start[i], end[i]
        if nums[0, a] == nums[0, b] and bag[a] != bag[b]:
            examples.append([k, S[k], int(nums[0, a])])
        before += (nums[:, a] == nums[:, b]) & (bag[a] != bag[b])
        j = end[u[:, i]]
        after += (nums[0, a] == nums[0, j]) & (bag[a] != bag[j])
    assert len(examples) == before[0] == after[0]
    return dict(
        headings=sum(k in S for k in pool),
        complete=len(ids),
        exact=int(sum(start == end)),
        numerical=metric(before),
        moves=metric(after),
        examples=examples,
    ), np.column_stack([before, after])


def routes(D, S, pool):
    groups = defaultdict(list)
    for k in sorted(pool):
        if k in S:
            groups[S[k][0]].append(k)
    result = {}
    for accept in ("all", "language", "bin"):
        links = defaultdict(list)
        enhanced = defaultdict(list)
        examples = []
        for (a, b), items in list(groups.items()):
            for k in items:
                for q in groups[b, a]:
                    if family(k) == family(q) or (
                        accept != "all" and D[k].code != D[q].code
                    ):
                        continue
                    if accept == "bin" and D[k].letters // 30 != D[q].letters // 30:
                        continue
                    links[k].append(q)
                    if pairs(S, k, q)[1]:
                        enhanced[k].append(q)
                        examples.append([k, q, a, b, S[q][1][0], val(a)])
        stats = {}
        for key, g in [("mirror", links), ("plus", enhanced)]:
            incoming = Counter(q for xs in g.values() for q in xs)
            walks = []
            for k in g:
                seen = []
                while k not in seen:
                    seen.append(k)
                    if len(g.get(k, [])) != 1:
                        break
                    k = g[k][0]
                walks.append(seen)
            stats[key] = dict(
                edges=sum(map(len, g.values())),
                origins=len(g),
                successors=Counter(map(len, g.values())),
                predecessors=Counter(incoming.values()),
                longest=max(map(len, walks), default=0),
                six=sum(len(v) >= 6 for v in walks),
            )
        result[accept] = dict(**stats, evidence=examples)
    return result


def shared(books):
    g = load("prayers-graphs.json.gz")
    index = defaultdict(list)
    for b, rows in books.items():
        for i, (page, v) in enumerate(rows.items()):
            for k, x in v:
                if len(v) == 1 and not x:
                    index[k].append((b, i, page))
    out = {}
    for part, a in g.items():
        if not part.endswith("completed"):
            continue
        info = Counter()
        evidence = []
        for lab, r in a.items():
            for i, j, z, e in r["edges"]:
                if [i, j] not in r["abjad"]["forced"]:
                    continue
                left, right = r["records"][i][0], r["records"][j][0]
                info["total"] += 1
                shared = False
                for h, v, p in index[left]:
                    for u, w, q in index[right]:
                        if h == u:
                            shared = True
                            if abs(v - w) == 1:
                                evidence.append([left, right, z, e, h, p, q])
                info["share"] += int(shared)
        out[part] = dict(count=info, examples=evidence)
    return out


def main(src, folder):
    D = documents(src, folder)
    raw = editions(folder)
    alph = keys(9999, 210176, True)
    rng = np.random.default_rng(210176)
    pool = {
        k: d
        for k, d in D.items()
        if family(k) == k and family(k) not in SKIP and not d.marked
    }
    a = {"exemplars": SEED, "shared": shared(raw), "pool": len(pool)}
    trials = {}
    info = {"references": raw}
    for disjoint in (True, False):
        name = "disjoint" if disjoint else "inclusive"
        info[name] = inclusion(D, raw, disjoint)
    for broad in (False, True):
        S = profile(D, broad)
        tag = "broad" if broad else "fixed"
        assert pairs(S, *SEED) == (True, True, True)
        res = {"seed": [S[k] for k in SEED], "routes": routes(D, S, pool)}
        info[tag] = {k: S[k] for k in S}
        res["internal"], u = internal(D, S, pool, alph, rng)
        trials[tag + "/internal"] = u.tolist()
        print(
            tag,
            "internal",
            res["internal"]["complete"],
            res["internal"]["numerical"],
            "routes",
            res["routes"]["all"]["mirror"]["edges"],
            res["routes"]["all"]["plus"]["edges"],
            flush=True,
        )
        for name in ("disjoint", "inclusive"):
            inc = info[name]
            for label, books in [
                ("reference", {k: v for k, v in inc.items() if k != "NFR"}),
                ("rest", {"NFR": inc["NFR"]}),
            ]:
                key = name + "/" + label
                res[key], v = adjacent(D, S, books, alph, rng)
                trials[tag + "/" + key] = v.tolist()
                print(tag, key, res[key]["permuted"], flush=True)
        a[tag] = res
    p = {k: v["p"] for k, v in a["fixed"]["disjoint/reference"]["permuted"].items()}
    p["internal"] = a["fixed"]["internal"]["numerical"]["p"]
    a["holm"] = holm(p)
    save("mirrors.json", a)
    save("mirrors-trials.json.gz", trials)
    save("mirrors-records.json.gz", info)


if __name__ == "__main__":
    main(*sys.argv[1:])
