"""Compare the surviving stretches, and every poem, with random orders of their own units."""

import csv
import json
import random
from statistics import median
import sys

import run
from run import G, build_text, pool
from streams import HERE, M, background, counts, decoders, half, load, model, scan, show, streams

RUNS = 9999


def best(seq, h, kind_models, maps):
    top = 0.0, 1, ""
    for direction in (1, -1):
        line = seq[::direction]
        s, a, b = scan(line, background(line, kind_models[direction]), G["text"][1 - h], maps)
        if s > top[0]:
            top = s, direction, show(maps[n % len(maps)][line[n]] for n in range(a, b))
    return top


def shuffled(job):
    pin, family, label, decoding = job
    parts = dict(G["texts"])[pin]
    seq = next(s for f, l, s, _ in streams(parts) if f == family and l == label)
    h = half(pin)
    kind = label if family == "E" else ""
    models = {d: G["streams"][False][family, kind, d, 1 - h] for d in (1, -1)}
    maps = next(m for keyed in (False, True) for n, m in decoders(keyed) if n == decoding)
    observed = best(seq, h, models, maps)
    rng, n, sample = random.Random(f"{job}"), 0, []
    line = list(seq)
    runs = RUNS if len(seq) < 20000 else 199
    for i in range(runs):
        rng.shuffle(line)
        other = best(line, h, models, maps)
        n += other[0] >= observed[0]
        if i < 30:
            sample.append(other)
    return dict(text=pin, family=family, stream=label, decoding=decoding, length=len(seq),
                score=round(observed[0], 2), direction=observed[1], reading=observed[2], runs=runs,
                as_high=n, p=(n + 1) / (runs + 1), initials=show(seq) if len(seq) < 400 else ""), sample


def holm(rows):
    order, high = sorted(rows, key=lambda r: r["p"]), 0
    for i, r in enumerate(order):
        high = max(high, min(1, (len(order) - i) * r["p"]))
        r["holm"] = high


def main():
    G["texts"] = load(sys.argv[1])
    with pool() as workers:
        G["text"] = dict(workers.map(build_text, (0, 1)))
    _, models, _ = run.build_streams(False)
    G["streams"] = {False: models}
    result = {(r["control"], r["family"], r["keyed"]): r for r in json.loads((HERE / "result.json").read_text())}
    survivors = []
    for r in csv.DictReader(open(HERE / "stretches.csv", encoding="utf-8")):
        keyed = r["keyed"] == "True"
        if r["control"] == "True":
            continue
        group, control = (result[c, r["family"], keyed] for c in (False, True))
        score = float(r["score"])
        if score >= group["score_needed"] and (score > control["best"] or not control["passing"]):
            job = r["text"], r["family"], r["stream"], r["decoding"]
            if job not in survivors:
                survivors.append(job)
    poems = []
    for pin, parts in G["texts"]:
        sizes = [len(p) for p in parts]
        if len(sizes) >= 10 and 8 <= median(sizes) <= 16 and sum(8 <= n <= 16 for n in sizes) >= .6 * len(sizes):
            poems.append((pin, "C", "paragraphs", "plain"))
    with pool() as workers:
        a = list(workers.map(shuffled, survivors))
        b = list(workers.map(shuffled, poems))
    out = {}
    for name, rows in (("survivors", a), ("poems", b)):
        out[name] = [r for r, _ in rows]
        holm(out[name])
        out[name].sort(key=lambda r: r["p"])
        print(name, len(rows))
        for r in out[name]:
            print(" ", {k: v for k, v in r.items() if k != "initials"})
    out["shuffled_BH01380"] = next(s for r, s in a if r["text"] == "BH01380")
    (HERE / "recheck.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
