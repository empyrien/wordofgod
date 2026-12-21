"""Attribute matches to distinct families, keeping every hole in each original series."""

from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys
import re
import numpy as np

from paragraphs import samples, shingles, local, summary
from sentences import numbered, normalize, tokens, vector, value, LETTER, BOOKS, save
from materials import cache, holm, family, load
from inventory import catalog

POSITIONS = (
    Path(__file__).resolve().parent.parent
    / "tablet-order"
    / "sequence"
    / "sequence-positions.json.gz"
)


def blocked(cat):
    return {
        family(k)
        for k, r in cat.items()
        if re.search(r"(?:AMB|PMP|BRL_DA)#\d+", r["Publications"])
    }


def pairs(books, rejected):
    # Within each group the first recorded occurrence is retained for audit.
    by = [{}, {}]
    chosen = set()
    for name, rows in sorted(books.items()):
        for pos, (a, k) in enumerate(rows):
            if not k or not k.startswith("BH") or family(k) in rejected:
                continue
            chosen.add(k)
            for j in range(pos + 1, min(pos + 6, len(rows))):
                b, h = rows[j]
                if not h or not h.startswith("BH") or family(h) in rejected:
                    break
                pair = tuple(sorted([family(k), family(h)]))
                assert pair[0] != pair[1]
                by[int(j != pos + 1)].setdefault(pair, [name, k, h, pos + 1, j + 1])
    by[1] = {p: info for p, info in by[1].items() if p not in by[0]}
    return chosen, by


def prepare(vol, source, inventory):
    cat = catalog(inventory)
    books = load(POSITIONS)["books"]
    chosen, by = pairs(books, blocked(cat))
    relevant = {k for group in by for _, a, b, _, _ in group.values() for k in (a, b)}
    info = Counter()
    raw = defaultdict(list)
    # Use cumulative exact twelve-word fingerprints to minimize memory.
    seen = set()
    for code in BOOKS:
        for _, _, _, _, t, _ in numbered(vol, code):
            seen.update(shingles(tokens(normalize(t))))
    for k, n, t in cache(source):
        if k in chosen:
            raw[k].append((n, t))
    retained = []
    prior = set()
    loc = defaultdict(list)
    for k in sorted(raw):
        for n, t in sorted(raw[k]):
            words = tokens(t)
            if len(words) < 12:
                info["short"] += 1
                continue
            letters = "".join(words)
            if any(c not in LETTER for c in letters):
                info["unknown"] += 1
                continue
            v = vector(letters)
            if v in prior:
                info["vector"] += 1
                continue
            h = shingles(words)
            if not h.isdisjoint(seen):
                info["shingle"] += 1
                continue
            seen.update(h)
            prior.add(v)
            info["accepted"] += 1
            if k in relevant:
                loc[k].append(len(retained))
                retained.append((k, n, v))
    meta = dict(
        books=len(books),
        works=len(chosen),
        with_pairs=len(relevant),
        counts=info,
        with_units=len(loc),
        records=len(retained),
    )
    sets = []
    records = []
    for group in by:
        pairs_list = []
        detail = []
        for name, k, h, i, j in group.values():
            aa = loc.get(k, [])
            bb = loc.get(h, [])
            if not aa or not bb:
                continue
            detail.append([name, k, h, i, j, len(pairs_list), len(aa) * len(bb)])
            pairs_list.extend(product(aa, bb))
        sets.append(np.array(pairs_list, dtype=np.int32).reshape(-1, 2))
        records.append(detail)
    meta["opportunities"] = [
        dict(pairs=len(g), with_text=len(d), trials=len(q))
        for g, d, q in zip(by, records, sets)
    ]
    print(meta, flush=True)
    return meta, retained, sets, records


def count(sets, v):
    out = []
    for pairs in sets:
        eq = np.zeros(len(v), np.int64)
        near = np.zeros(len(v), np.int64)
        for start in range(0, len(pairs), 32768):
            q = pairs[start : start + 32768]
            z = np.abs(v[:, q[:, 0]] - v[:, q[:, 1]])
            eq += (z == 0).sum(axis=1)
            near += (z <= 25).sum(axis=1)
        out.append(np.column_stack((eq, near - eq)))
    return np.stack(out, axis=1)


def results(sets, s):
    n, m = map(len, sets)
    eq = s[:, 0, 0] * m - s[:, 1, 0] * n
    near = s[:, 0, 1] * m - s[:, 1, 1] * n
    raw = eq / (n * m)
    density = (50 * eq - near) / (50 * n * m)
    tests = dict(
        count=summary(s[:, 0, 0]),
        local=summary(local(s[:, 0])),
        difference=summary(raw),
        density_difference=summary(density),
    )
    return dict(
        tests=tests,
        holm=holm({k: z["p"] for k, z in tests.items()}),
        other=summary(s[:, 1, 0]),
        near=[summary(s[:, k, 1]) for k in [0, 1]],
    )


def explain(rows, detail, sets):
    ref = {(k, n): value(v) for k, n, v in rows}
    out = []
    for positions, a in zip(detail, sets):
        events = []
        dif = Counter()
        for book, k, h, i, j, first, size in positions:
            for x, y in a[first : first + size]:
                key, p, v = rows[x]
                title, q, u = rows[y]
                assert key == k and title == h
                z = value(v) - value(u)
                if abs(z) <= 25:
                    dif[abs(z)] += 1
                if not z:
                    more = []
                    for d in [-1, 1]:
                        t = 1
                        while (
                            (key, p + t) in ref
                            and (title, q + d * t) in ref
                            and ref[key, p + t] == ref[title, q + d * t]
                        ):
                            t += 1
                        more.append(t)
                    events.append([book, i, j, key, p, title, q, value(v), more])
        out.append(dict(histogram=[dif[i] for i in range(26)], events=events))
    return out


def run(vol, source, folder, out):
    meta, rows, sets, records = prepare(vol, source, folder)
    assert all(len(q) > 0 for q in sets)
    info = dict(input=meta)
    evidence = explain(rows, records, sets)
    print([len(z["events"]) for z in evidence], flush=True)
    v = np.array([r[-1] for r in rows], dtype=np.int32)
    assert np.max(v.sum(axis=1)) < 2**20
    for name, k in samples(9999):
        arrays = []
        for i in range(0, len(k), 48):
            arrays.append(count(sets, k[i : i + 48] @ v.T))
        a = np.vstack(arrays)
        assert a[0].tolist() == [
            [len(t["events"]), sum(t["histogram"][1:])] for t in evidence
        ]
        info[name] = results(sets, a)
        print(name, info[name]["holm"], flush=True)
    save(out / "neighbors.json", dict(**info, evidence=evidence))
    save(
        out / "neighbor-locations.json.gz",
        dict(rows=[[k, n, value(v)] for k, n, v in rows], series=records),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
