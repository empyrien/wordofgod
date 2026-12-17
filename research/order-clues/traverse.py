"""Cross-tablet distance readings. See traverse-plan.md before viewing labels."""

from pathlib import Path
from collections import Counter, defaultdict
import sys
import json
import numpy as np
from bridge import (
    records,
    catalogue,
    frame_index,
    common,
    key,
    load,
    KNOWN,
    digest,
    val,
    write,
    save,
    HERE,
)
from bridge_scores import sign
from refrain import HASHES, ab
from distance_model import training
from hashlib import sha256

RULES = ("residue", "units", "nineteen", "length", "unreduced", "title", "double")
VARIABLE = RULES[1:5]
ROLES = ("linked", "order", "other", "ordinary")
ORD = (3, 1, 4, 2, 7, 5, 8, 6)


def residual(a, b):
    counts = Counter(ab[c] for c in a) - Counter(ab[c] for c in b)
    return sum(v * n for v, n in counts.items())


def follow(rule, x, y, source, space):
    assert x != y and val(x) == val(y) > 0
    if rule == "double" and {x, y} != KNOWN:
        return [], "outside_pair"
    if rule == "residue":
        step = residual(x, y)
        assert step == residual(y, x)
        if not step:
            return [], "zero"
    elif rule == "title":
        step = val(x)
    elif rule == "double":
        step = 20
    else:
        step = None
    path = []
    cursor = 0
    for q in range(16):
        if step is None:
            if q >= len(source):
                return path, "source_end"
            word = source[q]
            if rule == "length":
                d = len(word)
            else:
                d = val(word)
                if d < 1:
                    return path, "unvalued"
                if rule != "unreduced":
                    base = 10 if rule == "units" else 19
                    d = 1 + (d - 1) % base
        else:
            d = step
        cursor += d
        if cursor > space:
            return path, "destination_end"
        path.append(cursor)
    return path, "complete"


def extract(text, runs):
    frames = frame_index(text, runs)
    known = load(HERE / "bridge-ledger.json.gz")
    assert known["runs"] == [[k, i + 1, j] for k, i, j in runs]
    result = {name: [] for name in RULES}
    for h, a, b, s, top, _ in known["links"]["0"]:
        if len(top) != 1:
            continue
        g = top[0]
        k, i, j = runs[h]
        m, p, q = runs[g]
        w = text[k]
        z = text[m]
        x, y = w[i + a], z[p + a]
        assert val(x) == val(y) and x != y and k != m
        f = w[i : i + a] + ("_",) + w[i + a + 1 : j]
        alt = sorted(
            (
                (-common(text, runs, h, u), key(runs, u, a), u)
                for v, indices in frames[f].items()
                if val(v) != val(x)
                for u in indices
                if runs[u][0] not in (k, m)
            )
        )
        for rule in RULES:
            off, stop = follow(rule, x, y, w[j : j + 16], len(z) - q)
            control = None
            if len(off) >= 8:
                control = next(
                    (
                        u
                        for _, _, u in alt
                        if len(text[runs[u][0]]) - runs[u][2] >= off[7]
                    ),
                    None,
                )
            result[rule].append(
                dict(h=h, a=a, g=g, alt=control, stop=stop, offsets=off)
            )
    for rows in result.values():
        assert len(rows) == 250
        rows.sort(key=lambda r: key(runs, r["h"], r["a"]))
    return result


def positions(row, runs, role="linked", block=0):
    g = row["alt"] if role == "other" else row["g"]
    k, _, j = runs[g]
    off = row["offsets"][block * 8 : block * 8 + 8]
    if role == "ordinary":
        off = list(
            range(row["offsets"][0] + 8 * block, row["offsets"][0] + 8 * block + 8)
        )
    if role == "order":
        off = [off[i - 1] for i in ORD]
    return k, [j + x for x in off]


def rawwords(text, loc):
    k, ls = loc
    return tuple(text[k][i - 1] for i in ls)


def unique(rows, runs, keep):
    seen = set()
    for row in rows:
        if len(row["offsets"]) < 8 or not keep(row):
            continue
        pin = runs[row["g"]][0]
        if pin not in seen:
            seen.add(pin)
            yield row


def score_block(model, matrix, positions):
    assert positions.min() >= 0 and positions.max() < len(matrix)
    return (
        model.values(matrix, positions[:, :-1].ravel(), positions[:, 1:].ravel())
        .reshape(-1, 7)
        .sum(axis=1)
    )


def describe(trials):
    return dict(
        observed=int(trials[0]),
        mean=float(trials[1:].mean()),
        at_least=int((trials[1:] >= trials[0]).sum()),
        p=float((trials >= trials[0]).mean()),
    )


def calculate(rule, rows, text, runs, model, cache):
    def matrix(k):
        if k not in cache:
            cache[k] = model.codes.matrix(text[k])
        return cache[k]

    def space(row):
        k, _, j = runs[row["g"]]
        return len(text[k]) - j - row["offsets"][7]

    def one(row, role):
        k, loc = positions(row, runs, role)
        return int(score_block(model, matrix(k), np.array([loc]) - 1)[0])

    full = [r for r in rows if len(r["offsets"]) == 16]
    usable = [r for r in rows if len(r["offsets"]) >= 8]

    def paths(rs):
        return len({(runs[r["g"]][0], tuple(positions(r, runs)[1])) for r in rs})

    stats = dict(
        stops=Counter(r["stop"] for r in rows),
        lengths=Counter(len(r["offsets"]) for r in rows),
        eight=len(usable),
        sixteen=len(full),
        positions_eight=paths(usable),
        records_eight=len({runs[r["g"]][0] for r in usable}),
        records_sixteen=len({runs[r["g"]][0] for r in full}),
    )
    trials = {}
    for row in usable:
        row["score"] = one(row, "linked")
        if row["alt"] is not None:
            row["other"] = one(row, "other")
            row["intact"] = one(row, "ordinary")
    can_shift = list(unique(rows, runs, lambda r: space(r) >= 19))
    if can_shift:
        table = []
        for row in can_shift:
            k, loc = positions(row, runs)
            scores = score_block(
                model, matrix(k), np.array(loc)[None, :] - 1 + np.arange(20)[:, None]
            )
            assert scores[0] == row["score"]
            row["phase"] = scores.tolist()
            table.append(scores)
        table = np.array(table)
        rng = np.random.default_rng(172100)
        choices = rng.integers(0, 20, size=(9999, len(table)))
        sim = np.vstack([table[:, 0], table[np.arange(len(table)), choices]])
        stats["phase"] = dict(
            n=len(table), sum=describe(sim.sum(axis=1)), peak=describe(sim.max(axis=1))
        )
        trials["phase"] = [sim.sum(axis=1).tolist(), sim.max(axis=1).tolist()]
    if rule in VARIABLE and usable:
        rng = np.random.default_rng(100172)
        arr = []
        for row in unique(rows, runs, lambda r: True):
            k, _, j = runs[row["g"]]
            delta = np.diff([0] + row["offsets"][:8])
            reordered = rng.permuted(np.tile(delta, (999, 1)), axis=1)
            offsets = np.cumsum(np.vstack([delta, reordered]), axis=1)
            assert np.all(offsets[:, -1] == row["offsets"][7])
            score = score_block(model, matrix(k), j - 1 + offsets)
            assert score[0] == row["score"]
            arr.append(score)
            row["instruction_rank"] = int((score >= score[0]).sum())
        sim = np.stack(arr, axis=1)
        stats["instructions"] = dict(
            n=len(arr), sum=describe(sim.sum(axis=1)), peak=describe(sim.max(axis=1))
        )
        trials["instructions"] = [sim.sum(axis=1).tolist(), sim.max(axis=1).tolist()]
    comp = list(unique(rows, runs, lambda r: "other" in r))
    if comp:
        win = sum(r["score"] > r["other"] for r in comp)
        loss = sum(r["score"] < r["other"] for r in comp)
        stats["control"] = dict(
            n=len(comp),
            controls=len({runs[r["alt"]][0] for r in comp}),
            wins=win,
            losses=loss,
            p=sign(win, loss),
            intact_better=sum(r["intact"] > r["score"] for r in comp),
        )
    return stats, trials


def sample(result, runs):
    picks = []
    used = set()
    for rule in RULES:
        rows = result[rule]
        local = set()
        for method, ix in [
            ("hash", range(len(rows))),
            (
                "score",
                sorted(range(len(rows)), key=lambda i: -rows[i].get("score", -(10**9))),
            ),
        ]:
            taken = 0
            for i in ix:
                r = rows[i]
                if "other" not in r:
                    continue
                k, z = positions(r, runs)
                if k in local or (k, tuple(z)) in used:
                    continue
                local.add(k)
                used.add((k, tuple(z)))
                picks.append([rule, i, method])
                taken += 1
                if taken == 2:
                    break
    return picks


def packet(picks, result, text, runs, out, raw):
    labels = {}
    decks = defaultdict(list)
    raw.mkdir(exist_ok=True)
    for n, (rule, i, method) in enumerate(picks, 1):
        row = result[rule][i]
        for b, role in enumerate(ROLES):
            loc = positions(row, runs, role)
            phrase = " ".join(rawwords(text, loc))
            assert len(phrase.split()) == 8
            uid = digest(f"distwords/{n}/{b}")[:10]
            sheet = (n - 1 + b) % 4
            assert uid not in labels
            labels[uid] = dict(
                n=n,
                rule=rule,
                index=i,
                method=method,
                role=role,
                sheet=sheet,
                loc=loc,
                digest=digest(phrase),
            )
            decks[sheet].append(uid + "\t" + phrase)
    hashes = []
    for i in range(4):
        doc = (
            "\n".join(
                sorted(decks[i], key=lambda line: digest("ordered-17/" + line[:10]))
            )
            + "\n"
        )
        (raw / f"blind{i}.tsv").write_text(doc)
        hashes.append(digest(doc))
    write(dict(hashes=hashes, labels=labels), out / "traverse-packets.json")


def main(original, other, out, raw):
    assert sha256(Path(other).read_bytes()).hexdigest() == HASHES[1]
    text = records(original)
    runs, _ = catalogue(text)
    result = extract(text, runs)
    save(result, out / "traverse-locations.json.gz")
    print("Addresses frozen", flush=True)
    model, meta = training([original, other])
    expected = json.loads((HERE / "distance-model.json").read_text())
    assert all(meta[k] == expected[k] for k in meta)
    stats = {}
    sims = {}
    cache = {}
    for rule, rows in result.items():
        z, sims[rule] = calculate(rule, rows, text, runs, model, cache)
        stats[rule] = z
        print(
            rule,
            z["eight"],
            z["sixteen"],
            z.get("phase"),
            z.get("instructions"),
            z.get("control"),
            flush=True,
        )
    picks = sample(result, runs)
    print("sample", len(picks), Counter(r for r, i, m in picks))
    packet(picks, result, text, runs, out, raw)
    save(result, out / "traverse-scored.json.gz")
    save(sims, out / "traverse-trials.json.gz")
    write(
        dict(rules=stats, sample=picks, model=meta["held_out"]),
        out / "traverse-summary.json",
    )


if __name__ == "__main__":
    assert residual("العلام", "المنان") == 100
    assert follow("units", "العلام", "المنان", ("يب", "ل", "ز"), 90) == (
        [2, 12, 19],
        "source_end",
    )
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
