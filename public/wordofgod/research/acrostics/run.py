"""Run: python3 run.py COLLECTION --power | --score"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
import math
import multiprocessing
import random

from streams import (ABJAD, FAMILIES, HERE, M, ORDER, background, counts, decoders, half, load,
                     model, scan, show, streams)

GROUPS = 14
ALPHA = .05
G = {}


def running(half_wanted):
    for pin, parts in G["texts"]:
        if half(pin) == half_wanted:
            yield [c for p in parts for w in p for c in w]


def build_text(h):
    return h, model(counts(running(h), ORDER), ORDER)


def build_streams(control):
    """Stream models by (family, kind, direction, half), and the number of starting places."""
    tables, starts = {}, {}
    for pin, parts in G["texts"]:
        for family, label, seq, _ in streams(parts, control):
            kind = label if family == "E" else ""
            starts[family] = starts.get(family, 0) + 2 * len(seq)
            for direction in (1, -1):
                key = family, kind, direction, half(pin)
                tables.setdefault(key, []).append(seq[::direction])
    return control, {k: model(counts(v, 3), 3) for k, v in tables.items()}, starts


def score_text(job):
    control, number = job
    pin, parts = G["texts"][number]
    other = 1 - half(pin)
    text_model, out = G["text"][other], []
    for family, label, seq, places in streams(parts, control):
        kind = label if family == "E" else ""
        for direction in (1, -1):
            line = seq[::direction]
            base = background(line, G["streams"][control][family, kind, direction, other])
            spots = places[::direction]
            for keyed in (False, True):
                for name, maps in decoders(keyed):
                    s, a, b = scan(line, base, text_model, maps)
                    if s > 9:
                        read = show(maps[n % len(maps)][line[n]] for n in range(a, b))
                        out.append((family, keyed, round(s, 2), pin, label, direction, name, b - a,
                                    spots[a][0] + 1, spots[b - 1][0] + 1, a, read))
    return control, out


def thresholds(starts):
    """Scores needed. Keyed groups have five decodings."""
    return {(f, k): math.log(GROUPS * starts[f] * (5 if k else 1) / ALPHA)
            for f in FAMILIES for k in (False, True)}


def pool():
    return ProcessPoolExecutor(16, mp_context=multiprocessing.get_context("fork"))


def plant(job):
    family, label, length, noise, seed = job
    rng = random.Random(f"{family}{label}{length}{noise}{seed}")
    usable = G["usable"][family, label]
    found = runs = 0
    for _ in range(400):
        for _ in range(10000):
            number = rng.choice(usable)
            choices = [x for x in streams(G["texts"][number][1]) if x[0] == family and x[1].startswith(label)
                       and len(x[2]) >= length]
            if choices:
                break
        else:
            return None
        seq = list(rng.choice(choices)[2])
        h = half(G["texts"][number][0])
        while True:
            source = rng.choice(G["texts"])
            if half(source[0]) == h and source[0] != G["texts"][number][0]:
                flat = [w for p in source[1] for w in p]
                at = rng.randrange(len(flat))
                phrase = [c for w in flat[at:at + length] for c in w][:length]
                if len(phrase) == length:
                    break
        phrase = [rng.randrange(M) if rng.random() < noise else c for c in phrase]
        at = rng.randrange(len(seq) - length + 1)
        seq[at:at + length] = phrase
        kind = label if family == "E" else ""
        base = background(seq, G["streams"][False][family, kind, 1, 1 - h])
        s, a, b = scan(seq, base, G["text"][1 - h], [list(range(M))])
        runs += 1
        found += s >= G["need"][family, False] and a < at + length and b > at
    return dict(family=family, length=length, noise=noise, found=found, runs=runs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("collection")
    parser.add_argument("--power", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    G["texts"] = load(args.collection)
    print(len(G["texts"]), "texts", flush=True)
    with pool() as workers:
        G["text"] = dict(workers.map(build_text, (0, 1)))
        built = list(workers.map(build_streams, (False, True)))
    G["streams"] = {c: m for c, m, _ in built}
    starts = {c: n for c, _, n in built}
    G["need"] = thresholds(starts[False])
    print(starts, {f"{f}{'k' if k else ''}": round(v, 1) for (f, k), v in G["need"].items()}, flush=True)
    if args.power:
        kinds = [("A", "words"), ("C", "paragraphs"), ("E", "ten"), ("F", "")]
        G["usable"] = {k: [i for i, (_, parts) in enumerate(G["texts"])
                           if any(x[0] == k[0] and x[1].startswith(k[1]) and len(x[2]) >= 12
                                  for x in streams(parts))] for k in kinds}
        for k in kinds:
            if k[0] == "E":
                G["usable"]["E", "ten"] = G["usable"][k]
        jobs = [(f, l, n, e, 1) for f, l in kinds for n in (12, 16, 20, 25, 30, 40, 60) for e in (0, .1)]
        with pool() as workers:
            rows = [r for r in workers.map(plant, jobs) if r]
        (HERE / "power.json").write_text(json.dumps(rows, indent=1) + "\n")
        for r in rows:
            print(r)
    if args.score:
        hits, best = [], {}
        with pool() as workers:
            jobs = [(c, i) for c in (False, True) for i in range(len(G["texts"]))]
            for control, out in workers.map(score_text, jobs, chunksize=20):
                for row in out:
                    hits.append((control,) + row)
        result = []
        for control in (False, True):
            for f in FAMILIES:
                for keyed in (False, True):
                    rows = sorted((h for h in hits if h[0] == control and h[1] == f and h[2] == keyed),
                                  key=lambda h: -h[3])
                    n = starts[control][f] * (5 if keyed else 1)
                    need = math.log(GROUPS * n / ALPHA)
                    top = rows[0] if rows else None
                    result.append(dict(control=control, family=f, keyed=keyed, starting_places=n,
                                       score_needed=round(need, 2), best=top and top[3],
                                       adjusted_p=min(1, GROUPS * n * math.exp(-top[3])) if top else 1,
                                       passing=sum(h[3] >= need for h in rows),
                                       texts=len({h[4] for h in rows if h[3] >= need})))
                    print(result[-1])
        (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
        with open(HERE / "stretches.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow("control family keyed score text stream direction decoding letters "
                       "first_paragraph last_paragraph offset reading".split())
            w.writerows(sorted((h for h in hits if h[3] >= 14), key=lambda h: (h[0], h[1], h[2], -h[3])))


if __name__ == "__main__":
    main()
