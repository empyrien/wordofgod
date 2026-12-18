"""Measure preservation of order using only indexed starts. No word extraction."""

import re
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np
from materials import documents, family, save, catalog
from mirrors import editions
from volumes import aqa

SELECT = re.compile(r"(INBA\d+|BLIB_Or\d+[ab]?|NLAI_BH[1-4]|KB_620)([#:.])(.+)")
POS = re.compile(r"(\d+)([a-w]?)(?:\.(\d+))?(?:-\d+(?:\.\d+)?)?([?x']*)")


def books(src, folder):
    d = documents(src, folder)
    c = catalog(Path(folder))
    m = defaultdict(lambda: defaultdict(list))
    skipped = Counter()
    for k, r in c.items():
        for t in re.sub("<[^>]+>", "", r["Manuscripts"]).split(","):
            t = t.strip()
            z = SELECT.fullmatch(t)
            if not z:
                continue
            b, separator, where = z.groups()
            if b == "BLIB_Or15734" and where[:2] in ("1.", "2."):
                b += "." + where[0]
                where = where[2:]
            if separator == "#":
                b += "#"
            q = POS.fullmatch(where)
            if not q:
                skipped[re.sub(r"\d+", "N", t)] += 1
                continue
            p, a, i, x = q.groups()
            m[b][int(p), a, int(i or 0)].append((k, bool(x)))
    for b, entries in (aqa(c) | editions(folder)).items():
        for loc, v in entries.items():
            m[b][int(loc.rstrip("ab")), loc[len(loc.rstrip("ab")) :], 0].extend(v)
    for k, r in c.items():
        for p, x in re.findall(
            r"\bAQA1#(\d+)(x?(?: p\.\d+[ab]?x?)?)",
            re.sub("<[^>]+>", "", r["Publications"]),
        ):
            if int(p) <= 20:
                m["AQA1"][int(p), "", 0].append((k, "x" in x))
    result = {}
    for b in sorted(m):
        repeated = Counter(family(k) for items in m[b].values() for k, x in items)
        rows = []
        for pos, items in sorted(m[b].items()):
            k = None
            if len(items) == 1:
                t, x = items[0]
                if not x and repeated[family(t)] == 1 and t in d and not d[t].marked:
                    k = t
            rows.append([list(pos), k])
        if sum(bool(k) for p, k in rows) >= 10:
            result[b] = rows
    return result, skipped


def consecutive(seq, book, lim):
    return np.array(
        [
            (i, j)
            for i, j in zip(seq, seq[1:])
            if j == i + 1 and (book[j][0][0] - book[i][0][0] <= lim if lim else True)
        ],
        dtype=int,
    ).reshape(-1, 2)


def comparison(a, b, x, y, lim, run_null, rng):
    u = {k: i for i, (_, k) in enumerate(x) if k}
    v = {k: i for i, (_, k) in enumerate(y) if k}
    keys = sorted(u.keys() & v.keys(), key=u.get)
    n = len(keys)
    if n < 10:
        return
    other = sorted(keys, key=v.get)
    inv = {k: i for i, k in enumerate(other)}
    z = np.array([inv[k] for k in keys])
    tau = 1 - 4 * int((z[:, None] > z)[np.triu_indices(n, 1)].sum()) / (n * (n - 1))
    low = abs(tau) < 0.5

    def edges(order, ids, book, key):
        slots = [ids[k] for k in order]
        ind = {ids[k]: key[k] for k in order}
        e = consecutive(slots, book, lim)
        if a.endswith("#") and book is x or b.endswith("#") and book is y:
            e = [(i, j) for i, j in e if book[j][0][0] == book[i][0][0] + 1]
        return [(ind[i], ind[j]) for i, j in e]

    ea = edges(keys, u, x, inv)
    eb = edges(other, v, y, inv)
    good = set(eb)
    links = []
    chains = []
    last = None
    for i, j in ea:
        sign = 1 if (i, j) in good else -1 if (j, i) in good else 0
        if not sign:
            continue
        g, h = other[i], other[j]
        links.append([g, h, sign])
        if last == (g, sign):
            chains[-1][1].append(h)
        else:
            chains.append([sign, [g, h]])
        last = h, sign
    record = dict(
        shared=n,
        tau=tau,
        reordered=low,
        edges=[len(ea), len(eb)],
        expected=2 * len(ea) * len(eb) / (n * (n - 1)),
        same=sum(t[2] == 1 for t in links),
        reverse=sum(t[2] == -1 for t in links),
        links=links,
        chains=chains,
    )
    if low and run_null and ea and eb:
        mask = np.zeros(n, dtype=bool)
        mask[[i for i, j in eb]] = True
        ii, jj = np.array(ea).T
        for key, width in [("full", n), ("ten", 10)]:
            counts = []
            for t in range(10):
                ids = np.tile(np.arange(n, dtype=np.int32), (1000 if t else 999, 1))
                for start in range(0, n, width):
                    batch = ids[:, start : start + width]
                    rng.permuted(batch, axis=1, out=batch)
                aa, bb = ids[:, ii], ids[:, jj]
                counts.extend(
                    np.sum(
                        (np.abs(aa - bb) == 1) & mask[np.minimum(aa, bb)], axis=1
                    ).tolist()
                )
            record[key] = dict(
                null=float(np.mean(counts)),
                p=(1 + sum(r >= len(links) for r in counts)) / 10000,
                hist=sorted(Counter(counts).items()),
            )
    return record


def main(src, folder):
    B, loss = books(src, folder)
    print(
        "volumes",
        len(B),
        sum(bool(k) for rows in B.values() for _, k in rows),
        loss.most_common(10),
    )
    save("sequence-positions.json.gz", dict(books=B, loss=loss))
    out = {}
    for lim in [4, 0]:
        rng = np.random.default_rng(36601)
        groups = {
            a + "|" + b: r
            for (a, x), (b, y) in combinations(B.items(), 2)
            if (r := comparison(a, b, x, y, lim, lim == 4, rng))
        }
        out[str(lim)] = groups
        for low in [True, False]:
            subset = {k: v for k, v in groups.items() if v["reordered"] == low}
            print(
                lim,
                low,
                len(subset),
                sum(v["same"] for v in subset.values()),
                sum(v["reverse"] for v in subset.values()),
                round(sum(v["expected"] for v in subset.values()), 2),
            )
            print(
                sorted(
                    [
                        (
                            v["same"] + v["reverse"],
                            k,
                            v["shared"],
                            round(v["tau"], 2),
                            max([len(p) for s, p in v["chains"]], default=0),
                        )
                        for k, v in subset.items()
                    ],
                    reverse=True,
                )[:10]
            )
    save("sequence-comparisons.json.gz", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
