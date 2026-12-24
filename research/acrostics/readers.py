"""Fairer shuffle for BH01380, and the sheet for the blind readers."""

import csv
import json
import random
import sys

import run
from recheck import best, RUNS
from run import G, build_text, pool
from streams import HERE, M, half, load, show, streams


def part(seed):
    rng, h = random.Random(f"late {seed}"), half("BH01380")
    models = {d: G["streams"][False]["C", "", d, 1 - h] for d in (1, -1)}
    head, tail, out = G["line"][:12], list(G["line"][12:]), []
    for _ in range(625):
        rng.shuffle(tail)
        out.append(best(head + tail, h, models, [list(range(M))]))
    return out


def main():
    G["texts"] = load(sys.argv[1])
    with pool() as workers:
        G["text"] = dict(workers.map(build_text, (0, 1)))
    _, models, _ = run.build_streams(False)
    G["streams"] = {False: models}
    texts = dict(G["texts"])
    G["line"] = next(s for f, _, s, _ in streams(texts["BH01380"]) if f == "C")
    with pool() as workers:
        others = [x for rows in workers.map(part, range(16)) for x in rows][:RUNS]
    n = sum(x[0] >= 29.68 for x in others)
    late = sorted((x for x in others if 15 <= len(x[2]) <= 22), reverse=True)[:5]
    rng = random.Random("sheet")
    real = []
    while len(real) < 4:
        pin, parts = rng.choice(G["texts"])
        words = [w for p in parts[1:] for w in p]
        if pin.startswith("BH") and len(words) > 30:
            at = rng.randrange(len(words) - 12)
            real.append((pin, show([c for w in words[at:at + 12] for c in w][:18])))
    survivors = [r for r in json.loads((HERE / "recheck.json").read_text(encoding="utf-8"))["survivors"]
                 if r["text"] in ("BH01380", "BB00001", "BB00003") or (r["text"] == "BB00005" and r["family"] == "D")]
    items = [("survivor", r["text"], r["reading"]) for r in survivors]
    items += [("shuffled", round(x[0], 2), x[2]) for x in late]
    items += [("control stream", a, b) for a, b in (
        ("BB00005", "مايااهلامهالايجدهوتحل"), ("BB00001", "هجتكهخاك"), ("BB00016", "لصفاطقسرجذيضماهمل"),
        ("BH00004", "وااولي"), ("BB00051", "كمنصرهم"))]
    items += [("real text",) + r for r in real]
    rng.shuffle(items)
    with open(HERE / "sheet-key.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("item", "kind", "source", "letters"))
        w.writerows((i, *x) for i, x in enumerate(items, 1))
    out = dict(runs=RUNS, as_high=n, p=(n + 1) / (RUNS + 1), highest=late)
    (HERE / "late-shuffle.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out)
    for i, x in enumerate(items, 1):
        print(i, *x)


if __name__ == "__main__":
    main()
