"""Compare deleting one piece with retaining all seven in near orders."""

from collections import Counter
from pathlib import Path
import sys
import numpy as np
from leave_alone import S, L, decision, flat
from whole_order import NEW, new_cases, held, after
from distance_model import training
from read_screen import load
from intact_spans import load as unpack, save, library
from number_lookup import write

HERE = Path(__file__).resolve().parent


def swaps():
    seq = [list(range(7))]
    for i in range(1, 5):
        x = seq[0].copy()
        x[i], x[i + 1] = x[i + 1], x[i]
        seq.append(x)
    return np.asarray(seq)


ORDER = swaps()
OPTIONS = (0, 2, 3, 4, 5)


def evaluate(model, parts):
    words = [w for seq in parts for x in seq for w in (x[0], x[-1])]
    # x[0] is at offset 2*i within a string, x[-1] at 2*i+1
    codes = model.codes.matrix(words)
    offset = 14 * np.arange(len(parts))[:, None, None]
    a = offset + 2 * ORDER[:, :-1] + 1
    b = offset + 2 * ORDER[:, 1:]
    return model.values(codes, a.ravel(), b.ravel()).reshape(-1, 5, 6).sum(axis=2)


def trial(seven, scores, z, correct=None):
    assert int(scores[0]) == z["before"]
    t = flat(seven)
    views = [flat([seven[j] for j in order]) for order in ORDER]
    assert views[0] == t
    options = [i for i, v in enumerate(views) if i == 0 or v != t]
    peak = int(max(scores[i] for i in options))
    top = [i for i in options if scores[i] == peak]
    a = after(z)
    v = dict(
        scores=scores.tolist(),
        excluded=[OPTIONS[i] for i in range(5) if i not in options],
        highest=[OPTIONS[i] for i in top],
        best=peak,
        after=a,
        contested=5 * peak >= 6 * a,
        unchanged_contests=5 * int(scores[0]) >= 6 * a,
    )
    if correct is not None:
        j = OPTIONS.index(correct)
        assert j > 0
        flag = views[j]
        v.update(
            no_change=flag == t,
            original_among=any(views[i] == flag for i in top),
            original_only=all(views[i] == flag for i in top),
            unique_location=top == [j],
        )
    return v


def analyze(data, prior, sources, model):
    out = []
    pending = []
    for q, (m, w, j) in zip(data, sources):
        assert m["pin"] == q["pin"]
        row = {k: q[k] for k in ("pin", "language", "position", "swap")}
        for sz in S:
            detail = q["parts"][str(sz)]
            calc, seq = new_cases((m, w, j), sz)
            assert calc["sha256"] == detail["sha256"]
            row[str(sz)] = {}
            c = q["language"] + str(sz)
            bounds = prior["bounds"][c]
            for t, pieces in zip(NEW, seq):
                u = {}
                row[str(sz)][t] = u
                pending.append(
                    (
                        u,
                        pieces,
                        detail["scores"][t],
                        q["swap"] if t == "neighbor" else None,
                        bounds,
                    )
                )
        out.append(row)
    for i in range(0, len(pending), 400):
        items = pending[i : i + 400]
        zs = evaluate(model, [x[1] for x in items])
        for (u, bits, z, exchange, bounds), vals in zip(items, zs):
            u.update(trial(bits, vals, z, exchange))
            g, _ = decision(z["gain"], bounds["gain"])
            u["base"] = g if after(z) > bounds["sum"] else 0
            u["retained"] = u["base"] if not u["contested"] else 0
    return out


def tab(rows, prior):
    result = {}
    for lang in L:
        for sz in S:
            k = lang + str(sz)
            cases = [r for r in rows if r["language"] == lang]
            counts = {}
            for t in NEW:
                a = Counter()
                for r in cases:
                    z = r[str(sz)][t]
                    target = r["position"] if t in ("insert", "matched", "exchange") else None
                    for rule in ("base", "retained"):
                        v = z[rule]
                        status = "decline" if not v else "correct" if v == target else "mistake"
                        a[rule + "_" + status] += 1
                        if t == "neighbor" and v in (r["swap"], r["swap"] + 1):
                            a[rule + "_moved"] += 1
                    a.update(
                        n=1,
                        contested=int(z["contested"]),
                        tied=int(len(z["highest"]) > 1),
                        unchanged_top=int(0 in z["highest"]),
                        best_contested=int(z["contested"] and bool(z["base"])),
                        unchanged_contests_deletion=int(
                            z["unchanged_contests"] and bool(z["base"])
                        ),
                    )
                    if t == "neighbor":
                        for u in (
                            "no_change",
                            "original_among",
                            "original_only",
                            "unique_location",
                        ):
                            a[u] += int(z[u])
                            if z["base"]:
                                a["proposed_" + u] += int(z[u])
                            if z["base"] and z["contested"]:
                                a["blocked_" + u] += int(z[u])
                p = prior["panels"][k]["transfer"]["cases"][t]
                for label in ("decline", "correct", "mistake"):
                    assert a["base_" + label] == p["joint_" + label]
                    a["retained_" + label] += 0
                assert sum(
                    a["retained_" + label] for label in ("decline", "correct", "mistake")
                ) == len(cases)
                counts[t] = a
            result[k] = counts
    return result


def earlier(paths, model, prior):
    old = {r["pin"]: r for r in load(HERE / "leave-alone.json")["previous"]}
    records = {
        u["pin"]: u
        for t, d in load(HERE / "intrusion.json")["panels"].items()
        if t[1:] in ("BB", "BH")
        for u in d["winners"]
    }
    assert len(old) == len(records) == 7
    books = {k: w for k, w, _, _ in library(paths, set(records))}
    out = []
    for h in prior["previous"]:
        k = h["pin"]
        b = [books[k][a - 1 : e] for a, e in records[k]["spans"]]
        alt = trial(b, evaluate(model, [b])[0], old[k]["scores"])
        out.append(
            dict(
                pin=k,
                options=alt,
                base=h["joint"],
                retained={v: j if not alt["contested"] else 0 for v, j in h["joint"].items()},
            )
        )
    return out


def main(paths, detail):
    data = unpack("whole-details.json.gz")
    prior = load(HERE / "whole-order.json")
    p, sources = held(paths[0])
    assert prior["selection"] == p and len(data) == len(sources)
    model, stats = training(paths[:2])
    old = load(HERE / "distance-model.json")
    assert all(old[k] == v for k, v in stats.items())
    results = analyze(data, prior, sources, model)
    save(results, detail)
    return dict(
        option_labels=OPTIONS, panels=tab(results, prior), previous=earlier(paths, model, prior)
    )


if __name__ == "__main__":
    write(main(sys.argv[1:4], sys.argv[4]), sys.argv[5])
