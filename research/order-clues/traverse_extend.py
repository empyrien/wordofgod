"""Extend fixed locations. Score the separate retrospective search only after selection."""

from collections import defaultdict
from pathlib import Path
import json
import sys
import numpy as np
from traverse import (
    RULES,
    ORD,
    positions,
    load,
    save,
    records,
    catalogue,
    training,
    HERE,
    describe,
    score_block,
    rawwords,
    digest,
    write,
)


def location(row, runs, role="linked"):
    a, x = positions(row, runs, role)
    if len(row["offsets"]) < 16:
        tail = row["offsets"][8:]
        _, _, j = runs[row["g"]]
        if role == "ordinary":
            return a, tuple(range(x[0], x[0] + len(row["offsets"])))
        if role == "order":
            tail = [tail[i - 1] for i in ORD if i <= len(tail)]
        return a, tuple(x + [j + v for v in tail])
    b, y = positions(row, runs, role, 1)
    assert a == b
    return a, tuple(x + y)


def select(folder, runs, rows):
    first = json.loads((folder / "traverse-grade.json").read_text())
    labels = json.loads((folder / "traverse-packets.json").read_text())["labels"]
    chosen = {}

    def add(rule, i, reason):
        k, loc = location(rows[rule][i], runs)
        case = chosen.setdefault((k, loc), dict(rule=rule, index=i, reasons=[]))
        case["reasons"].append(reason)

    near = False
    for uid, n, length, available, score in first["ranking"]:
        z = labels[uid]
        if length >= 6:
            add(z["rule"], z["index"], f"pass-{n}")
        elif available == 16 and not near:
            add(z["rule"], z["index"], f"near-{n}")
            near = True
    for rule in RULES:
        valid = [i for i, r in enumerate(rows[rule]) if len(r["offsets"]) == 16]
        if valid:
            add(rule, max(valid, key=lambda i: rows[rule][i]["score"]), f"first-{rule}")
    for uid, n, length, available, score in first["ranking"]:
        if length == 5 and available < 16:
            z = labels[uid]
            add(z["rule"], z["index"], f"short-{n}")
    return chosen, add


def search(rows, t, runs, model, add, out):
    table = {}
    matrices = {}
    grouped = defaultdict(list)
    for rule in RULES:
        pool = []
        for i, row in enumerate(rows[rule]):
            if len(row["offsets"]) != 16:
                continue
            k, loc = location(row, runs)
            if (k, loc) not in table:
                if k not in matrices:
                    matrices[k] = model.codes.matrix(t[k])
                n = 20 if loc[-1] + 19 <= len(t[k]) else 1
                pos = np.array(loc)[None, :] - 1 + np.arange(n)[:, None]
                scores = np.stack(
                    [
                        score_block(model, matrices[k], pos[:, j : j + 8])
                        for j in (0, 4, 8)
                    ],
                    axis=1,
                )
                assert scores[0, 0] == row["score"]
                table[k, loc] = dict(pin=k, loc=loc, refs=[], windows=scores.tolist())
                if n == 20:
                    grouped[k].append(scores.min(axis=1))
            table[k, loc]["refs"].append([rule, i])
            pool.append((min(table[k, loc]["windows"][0]), i))
        if pool:
            add(rule, max(pool, key=lambda z: z[0])[1], f"whole-{rule}")
    best = np.stack([np.max(grouped[k], axis=0) for k in sorted(grouped)])
    rng = np.random.default_rng(361172)
    idx = rng.integers(0, 20, (9999, len(best)))
    trials = np.r_[best[:, 0].max(), best[np.arange(len(best)), idx].max(axis=1)]
    result = dict(
        count=len(table),
        records=len(matrices),
        eligible=sum(map(len, grouped.values())),
        destinations=len(best),
        peak=describe(trials),
        all_peak=max(min(c["windows"][0]) for c in table.values()),
    )
    print(result, flush=True)
    save(
        dict(paths=list(table.values()), trials=trials.tolist()),
        out / "traverse-search.json.gz",
    )
    return result


def sheets(chosen, t, runs, rows, raw, out, stats):
    decks = [[], [], []]
    labels = {}
    incomplete = []
    n = 0
    for (k, loc), case in chosen.items():
        if len(loc) < 16:
            incomplete.append(dict(**case, loc=[k, loc]))
        n += 1
        r = rows[case["rule"]][case["index"]]
        for b, role in enumerate(("linked", "order", "ordinary")):
            addr = location(r, runs, role)
            words = " ".join(rawwords(t, addr))
            assert len(words.split()) == len(loc)
            uid = digest(f"held-words/{n}/{b}")[:10]
            sheet = (n - 1 + b) % 3
            assert uid not in labels
            labels[uid] = dict(
                n=n, role=role, loc=addr, digest=digest(words), sheet=sheet, **case
            )
            decks[sheet].append(uid + "\t" + words)
    hashes = []
    for i, deck in enumerate(decks):
        s = (
            "\n".join(sorted(deck, key=lambda line: digest("hold17/" + line[:10])))
            + "\n"
        )
        hashes.append(digest(s))
        (raw / f"held{i}.tsv").write_text(s)
    print(n - len(incomplete), "complete,", len(incomplete), "incomplete")
    write(
        dict(hashes=hashes, labels=labels, incomplete=incomplete, search=stats),
        out / "traverse-extension.json",
    )


def main(original, other, out, raw):
    t = records(original)
    runs, _ = catalogue(t)
    rows = load(out / "traverse-scored.json.gz")
    chosen, add = select(out, runs, rows)
    model, meta = training([original, other])
    check = json.loads((HERE / "distance-model.json").read_text())
    assert all(meta[k] == check[k] for k in meta)
    stats = search(rows, t, runs, model, add, out)
    sheets(chosen, t, runs, rows, raw, out, stats)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
