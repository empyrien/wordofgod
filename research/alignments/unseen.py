"""A fixed-order, open-vocabulary check of two successive 15-letter blocks.
The supplied replies play no role in the extraction or language models.
"""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

from sentences import normalize, get, HERE, save
from anywhere import maps_in
from materials import cache, holm

sys.path.insert(0, str(HERE.parent / "abjad-weights"))
from questions import read_questions  # noqa: E402

SEED = 1154698
DRAWS = 999


def strips(folder):
    get(Path(folder), "kitab-i-aqdas")
    base = read_questions(Path(folder) / "kitab-i-aqdas.xhtml")
    return {r.id: normalize(r.question).replace(" ", "") for r in base}


def train(path, related):
    for k, n, t in cache(path, related):
        if related or k.startswith("BB") and k != "BB00506":
            yield t.replace(" ", "")


def encode(seq, alphabet):
    table = str.maketrans(dict(zip(alphabet, range(1, len(alphabet) + 1))))
    return np.frombuffer(seq.translate(table).encode("latin1"), dtype=np.uint8)


def models(original, related, queries):
    samples = {"BB": list(train(original, False)), "AB": list(train(related, True))}
    abc = sorted(
        set("".join(queries.values()) + "".join(s for a in samples.values() for s in a))
    )
    n = len(abc)
    assert n < 100 and " " not in abc
    lookup = {}
    sizes = {}
    for key, lines in samples.items():
        # Explicitly mask the n-grams crossing paragraph boundaries.
        seq = encode("".join(lines), abc).astype(np.int32)
        cuts = np.cumsum(list(map(len, lines)))
        sizes[key] = [len(lines), len(seq)]
        vals = seq - 1
        parts = []
        for order in (3, 4):
            length = len(vals) - order + 1
            valid = np.ones(length, dtype=bool)
            for diff in range(1, order):
                invalid = cuts - diff
                valid[invalid[(invalid >= 0) & (invalid < length)]] = False
            code = vals[:length].copy()
            for j in range(1, order):
                code = code * n + vals[j : j + length]
            freqs = np.bincount(code[valid], minlength=n**order).reshape(-1, n)
            assert freqs.sum() == sum(max(0, len(line) - order + 1) for line in lines)
            den = freqs.sum(axis=1, keepdims=True)
            parts.append(np.log((freqs + 0.1) / (den + 0.1 * n)).reshape(-1))
        lookup[key] = parts
    return abc, sizes, lookup


def scores(code, n, table):
    # code has shape (..., 15), entries indexed from zero, order in writing.
    z = code.astype(np.int32)
    trigram = (z[..., 1:-2] * n + z[..., 2:-1]) * n + z[..., 3:]
    four = z[..., :-3] * (n**3) + trigram
    return {
        key: ((a[trigram] + b[four]) * 0.5).mean(axis=-1)
        for key, (a, b) in table.items()
    }


def best(records):
    # records rows = map, cols = question. Preserve all ties at 1e-12.
    m = records.max()
    idx = np.argwhere(np.abs(records - m) < 1e-12)
    loc = sorted((int(j), int(i)) for i, j in idx)
    avgs = records.mean(axis=1)
    common = np.flatnonzero(np.abs(avgs - avgs.max()) < 1e-12)
    ties = []
    for i in common:
        qidx = np.flatnonzero(np.abs(records[i] - records[i].max()) < 1e-12)
        ties.extend([int(j), int(i)] for j in qidx)
    return dict(
        peak=dict(value=float(m), choices=loc),
        common=dict(
            value=float(avgs.max()), maps=common.tolist(), choices=sorted(ties)
        ),
    )


def apply(seq, rule):
    return "".join(seq[s + i] for s in range(0, len(seq) - 14, 15) for i in rule)


def digest(s):
    return sha256(s.encode()).hexdigest()


def packet(queries, observed, rival):
    records = {}
    for model in observed:
        for mode in ("peak", "common"):
            a = observed[model][mode]["chosen"]
            b = rival[model][mode]["chosen"]
            for source, choice in [("main", a), ("alternative", b), ("ordinary", a)]:
                q = choice["q"]
                seq = queries[q]
                rule = [x - 1 for x in choice["positions"]]
                if source == "ordinary":
                    rule = list(range(15))
                text = apply(seq, rule)
                for which, start in [("opening", 0), ("next", 30)]:
                    part = text[start : start + 30]
                    if len(part) == 30:
                        code = digest(f"packet-1154698-{part}")[:7].upper()
                        lab = [model, mode, source, which, q]
                        if code in records:
                            assert records[code]["letters"] == part
                            records[code]["from"].append(lab)
                        else:
                            records[code] = {"letters": part, "from": [lab]}
            # Also include the first null order on the exact same question as the selected real one.
            pos = rival[model][mode]["chosen"]["positions"]
            q = a["q"]
            for which, start in [("opening", 0), ("next", 30)]:
                part = apply(queries[q], [x - 1 for x in pos])[start : start + 30]
                if len(part) != 30:
                    continue
                code = digest(f"packet-1154698-{part}")[:7].upper()
                lab = [model, mode, "same_letters", which, q]
                if code in records:
                    assert records[code]["letters"] == part
                    records[code]["from"].append(lab)
                else:
                    records[code] = {"letters": part, "from": [lab]}
    return dict(sorted(records.items()))


def run(folder, original, related, out, masked=None):
    q, a, rules = maps_in(out)
    qr = strips(folder)
    abc, sizes, lookup = models(original, related, qr)
    n = len(abc)
    ids = [j for j, s in qr.items() if len(s) >= 30]
    assert len(ids) == 69 and len(qr) == 103
    ss = [qr[j][:30] for j in ids]
    obs = encode("".join(ss), abc).reshape(len(ids), 2, 15) - 1
    intact = scores(obs, n, lookup)
    tests = {"transfers": {}, "calibration": {}}
    base = np.asarray(rules, dtype=np.int32)
    rng = np.random.default_rng(SEED)
    values = {lab: {a: [] for a in ("peak", "common")} for lab in lookup}
    forecasts = []
    for d in range(DRAWS + 1):
        # Column permutation gives all 96 maps onto one new response arrangement.
        if d == 0:
            p = base
        else:
            order = rng.permutation(15)
            pat = base[:, order]
            p = (
                np.asarray(sorted(tuple(row) for row in pat), dtype=np.int32)
                if d == 1
                else pat
            )
        table = scores(obs[:, :, p].transpose(2, 0, 1, 3), n, lookup)
        rec = {}
        for lab, mat in table.items():
            weak = mat.min(axis=2)
            if d:
                values[lab]["peak"].append(float(weak.max()))
                values[lab]["common"].append(float(weak.mean(axis=1).max()))
            if d > 1:
                continue
            win = best(weak)
            for mode, w in win.items():
                i, j = w["choices"][0]
                key = ids[i]
                rule = [int(x) for x in p[j]]
                seq = apply(qr[key], rule)
                assert Counter(seq[:30]) == Counter(qr[key][:30])
                nxt = None
                if len(seq) >= 60:
                    nxt = scores(encode(seq[30:60], abc).reshape(2, 15) - 1, n, lookup)[
                        lab
                    ].tolist()
                w["chosen"] = dict(
                    q=key,
                    positions=[i + 1 for i in rule],
                    scores=mat[j, i].tolist(),
                    next=nxt,
                    sha256=digest(seq),
                )
                w["choices"] = [
                    [ids[idx], int(id_map + 1)] for idx, id_map in w["choices"]
                ]
                if "maps" in w:
                    w["maps"] = [int(m) + 1 for m in w["maps"]]
            rec[lab] = win
        if d <= 1:
            forecasts.append(rec)
    # Positive control. Plant one original first question by inverting the known rule.
    # Check score and exact recovery with the full optimizer.
    for k in lookup:
        u = intact[k].min(axis=1)
        bestq = int(u.argmax())
        planted = obs[bestq][:, np.argsort(base[0])]
        answer = planted[:, base].transpose(1, 0, 2)
        assert np.array_equal(answer[0], obs[bestq])
        trial = scores(answer, n, lookup)[k].min(axis=1)
        tests["calibration"][k] = dict(
            intact_mean=float(u.mean()),
            intact_median=float(np.median(u)),
            intact_best=float(u.max()),
            above=int((u > forecasts[0][k]["peak"]["value"]).sum()),
            plant_question=ids[bestq],
            plant_top=1 + int(np.sum(trial > trial[0] + 1e-12)),
        )
    pv = {}
    for k in values:
        for which, vals in values[k].items():
            v = forecasts[0][k][which]["value"]
            tally = sum(t >= v - 1e-12 for t in vals)
            key = k + "_" + which
            pv[key] = (1 + tally) / (DRAWS + 1)
            tests["transfers"][key] = dict(
                actual=v,
                null=np.quantile(vals, [0, 0.05, 0.5, 0.95, 1]).tolist(),
                hits=tally,
                p=pv[key],
            )
    for key, adj in holm(pv).items():
        tests["transfers"][key]["holm"] = adj
    pack = packet(qr, *forecasts)
    if masked:
        Path(masked).write_text(
            "".join(code + "\t" + row["letters"] + "\n" for code, row in pack.items())
        )
    return dict(
        eligible=ids,
        next=[j for j in ids if len(qr[j]) >= 60],
        source=len(qr),
        alphabet=abc,
        sizes=sizes,
        forecasts=forecasts,
        tests=tests,
        packet={
            c: {"from": d["from"], "sha256": digest(d["letters"])}
            for c, d in pack.items()
        },
        seed=SEED,
        draws=DRAWS,
    )


if __name__ == "__main__":
    dest = Path(sys.argv[4])
    save(dest / "unseen.json.gz", run(*sys.argv[1:4], dest, *sys.argv[5:]))
