"""Hold first and last pieces fixed. Distinguish source adjacency from new joins."""

from collections import Counter
from itertools import permutations
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
from number_lookup import write
from intact_spans import fetch, load_pieces, load as unpack, payload
from read_screen import load
from distance_cases import cases

HERE = Path(__file__).resolve().parent
PERMS = np.asarray([(0,) + r + (5,) for r in permutations((1, 2, 3, 4))], dtype=int)
A = PERMS[:, :-1]
B = PERMS[:, 1:]
N = 9999
SEED = 103618
EMPTY = -(10**12)


def inherited(bits, previous, following):
    start = np.asarray([e[0] for e in bits])
    last = np.asarray([e[-1] for e in bits])
    return (
        (last[:, None] == np.asarray(previous)[None, :])
        | (start[None, :] == np.asarray(following)[:, None])
    ) & ~np.eye(6, dtype=bool)


def windows(d, mask):
    s = d[A, B]
    copied = mask[A, B]
    candidate = np.zeros(24, dtype=bool)
    for i in range(3):
        candidate |= ~copied[:, i : i + 3].any(axis=1)
    matrix = np.stack([s.sum(axis=1), np.where(copied, 0, s).sum(axis=1)])
    z = matrix * 24 - matrix.sum(axis=1)[:, None]
    assert not np.any(z.sum(axis=1))
    return z, candidate, copied


def text(bits, n):
    return tuple(t for i in PERMS[n] for t in bits[i])


def order(bits, z, ok):
    for j, support in enumerate((ok, np.ones(24, dtype=bool))):
        for n in sorted(range(1, 24), key=lambda n: (-z[n], n)):
            if support[n] and text(bits, 0) != text(bits, n):
                return n, not j
    return None, None


def table(row, z, ok, copied, bits, point=0):
    item, valid = order(bits, z[point], ok)
    fields = ("pin", "family", "block", "first_piece", "words", "id", "kind", "language")
    out = {k: row[k] for k in fields if k in row}
    out.update(
        scores=z[point].tolist(),
        eligible=ok.nonzero()[0].tolist(),
        inherited=copied[0].tolist(),
        greater=int((z[point] > z[point, 0]).sum()),
        tied=int((z[point] == z[point, 0]).sum()),
        alternative=item,
        alternative_eligible=valid,
        alternative_inherited=copied[item].tolist() if item is not None else None,
    )
    return out


def control_rows(data, cache):
    selected = []
    all_results = {}
    payloads = {
        m["id"]: u
        for m, _, u in cases(cache, HERE / "distance-prose.tsv")
        if m["length"] == 45 and m["change"] == "intact"
    }
    for typ in ("three", "singles"):
        rr = []
        for p in data["positive"]:
            t = payloads[p["id"]]
            v = (
                [t[j : j + 3] for j in range(13, 31, 3)]
                if typ == "three"
                else [(q,) for q in t[19:25]]
            )
            s, ok, h = windows(np.array(p[typ]["directed"]), np.zeros((6, 6), bool))
            assert (s[0] == s[1]).all() and ok.all()
            rr.append(table(p, s, ok, h, v))
        all_results[typ] = dict(
            cases=rr,
            above=sum(x["scores"][0] > 0 for x in rr),
            top=sum(not x["greater"] for x in rr),
            unique=sum(x["greater"] == 0 and x["tied"] == 1 for x in rr),
            n=len(rr),
        )
        if typ == "three":
            for lang in ("ar", "fa"):
                for src in (False, True):
                    part = [
                        a["id"]
                        for a in rr
                        if a["language"] == lang and (a["kind"] == "source") == src
                    ]
                    assert len(part) == 12
                    selected.extend(part[-3:])
    return dict(results=all_results, review=selected)


def count(current):
    report = Counter()
    for name, z in zip(("all", "novel"), current):
        q = int(z[0])
        best = int(z.max())
        tied = int((z == q).sum())
        key = name + "_"
        report.update(
            {
                key + "numerator": q,
                key + "top": int(q == best),
                key + "top_only": int(tied == 1 and q == best),
                key + "all_tied": int(tied == 24),
                key + "tied": int(tied > 1),
                key + "above": int(q > 0),
                key + "below": int(q < 0),
            }
        )
    return report


def process(rows, records, word_map, known, research):
    rng = np.random.Generator(np.random.PCG64(SEED))
    observed = np.zeros(2, dtype=np.int64)
    simulated = np.zeros((2, N), dtype=np.int64)
    peaks = np.full(N, EMPTY, dtype=np.int64)
    actual = EMPTY
    winners = {}
    stats = {}
    first = {}
    pkey = None
    for row in rows:
        k = row["pin"]
        if k != pkey:
            pkey = k
            r = records[k]
            w = word_map[k]
            pieces = load_pieces(r, w)
            record = stats.setdefault(k, Counter())
        j = row["first_piece"] - 1
        locations = r["locations"][j : j + 6]
        bits = pieces[j : j + 6]
        mask = inherited(
            bits, [w[a - 2] for a, _, _, _ in locations], [w[b] for _, b, _, _ in locations]
        )
        z, ok, copied = windows(np.array(row["directed"], dtype=np.int64), mask)
        record.update(count(z))
        record.update(
            n=1,
            eligible=int(ok[0]),
            inherited_joins=int(copied[0].sum()),
            eligible_alternatives=int(ok.sum()),
            no_alternatives=int(ok.sum() == int(ok[0])),
        )
        if (k, row["block"]) in known:
            first[k] = table(row, z, ok, copied, bits, 1)
            first[k]["all_scores"] = z[0].tolist()
        f = row["family"]
        if ok[0]:
            actual = max(actual, int(z[1, 0]))
            if f not in winners or z[1, 0] > winners[f]["scores"][0]:
                winners[f] = table(row, z, ok, copied, bits, 1)
        draw = rng.integers(0, 24, N)
        observed += z[:, 0]
        simulated += z[:, draw]
        np.maximum(peaks, np.where(ok, z[1], EMPTY)[draw], out=peaks)
    counts = Counter()
    for t in stats.values():
        counts.update(t)
    assert counts["n"] == len(rows)

    def tail(s, v):
        if v == EMPTY:
            return None
        high = int((s >= v).sum())
        low = int((s <= v).sum())
        return dict(
            numerator=int(v),
            above_or_equal=high,
            below_or_equal=low,
            upper=(high + 1) / (N + 1),
            lower=(low + 1) / (N + 1),
        )

    maximum = tail(peaks, actual)
    if research and maximum is not None:
        maximum["adjusted"] = min(1, 4 * maximum["upper"])
    return dict(
        counts=counts,
        by_record=stats,
        original_leaders=first,
        all_edges=tail(simulated[0], observed[0]),
        new_edges=tail(simulated[1], observed[1]),
        maximum=maximum,
        empty=int((peaks == EMPTY).sum()),
        leading=sorted(winners.values(), key=lambda r: (-r["scores"][0], r["pin"], r["block"]))[
            :3
        ],
    )


def check():
    rng = np.random.Generator(np.random.PCG64(24))
    quant = 0
    for _ in range(220):
        w = rng.integers(0, 9, 30).tolist()
        bits = [tuple(w[j + 1 : j + 4]) for j in range(0, 30, 5)]
        d = rng.integers(-40000, 40000, (6, 6))
        mask = inherited(bits, w[::5], w[4::5])
        z, ok, copied = windows(d, mask)
        agg = []
        for j, t in enumerate(PERMS):
            all0 = 0
            new = 0
            run = 0
            best = 0
            for i, (a, b) in enumerate(zip(t, t[1:])):
                x = (w[a * 5 + 3], w[b * 5 + 1])
                seen = x == tuple(w[a * 5 + 3 : a * 5 + 5]) or x == tuple(w[b * 5 : b * 5 + 2])
                assert copied[j, i] == seen
                all0 += d[a, b]
                if seen:
                    run = 0
                else:
                    new += d[a, b]
                    run += 1
                    best = max(best, run)
            assert ok[j] == (best >= 3)
            agg.append((all0, new))
            quant += 1
        assert all(
            sum(agg[i][k] - r[k] for r in agg) == z[k, i] for i in range(24) for k in range(2)
        )
    return quant


def run(paths):
    data = load(HERE / "intact.json")
    prev = unpack("intact-blocks.json.gz")
    layout = unpack("intact-spans.json.gz")
    for k, v in [("blocks", prev), ("spans", layout)]:
        assert sha256(payload(v)).hexdigest() == data["hash_uncompressed"][k]
    result = dict(
        orders=(PERMS + 1).tolist(),
        score_divisor=24 * data["scale"],
        draws=N,
        seed=SEED,
        tests=check(),
        positive=control_rows(data, paths[0]),
        panels={},
    )
    words = fetch(paths, layout["panels"])
    for label, S in data["panels"].items():
        print(label, flush=True)
        records = {v["pin"]: v for v in layout["panels"][label]["chosen"]}
        known = {(r["pin"], r["block"]) for r in S["leading"]}
        result["panels"][label] = process(
            prev[label], records, words, known, label[1:] in ("BH", "BB")
        )
    return result


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
