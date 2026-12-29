"""All texts of 10 to 400 paragraphs against random orders (third addendum), and Test 2 with its power."""

import csv
import json
import random
import sys

import run
from recheck import best, holm
from run import G, build_text, pool
from streams import HERE, M, ORDER, half, load, show, streams

RUNS = 1999
PLAIN = [list(range(M))]


def every(number):
    pin, parts = G["texts"][number]
    h, out = half(pin), []
    for family, _, seq, _ in streams(parts):
        if family not in "CD":
            continue
        models = {d: G["streams"][False][family, "", d, 1 - h] for d in (1, -1)}
        observed = best(seq, h, models, PLAIN)
        rng, line = random.Random(f"{pin} {family}"), list(seq)
        n = 0
        for _ in range(RUNS):
            rng.shuffle(line)
            n += best(line, h, models, PLAIN)[0] >= observed[0]
        out.append(dict(text=pin, family=family, paragraphs=len(seq), score=round(observed[0], 2),
                        direction=observed[1], reading=observed[2], p=(n + 1) / (RUNS + 1)))
    return out


def fit(seq, text_model):
    """Mean log probability per letter under the text model."""
    total = index = depth = 0
    top, keep = ORDER - 1, M ** (ORDER - 1)
    for c in seq:
        index = index * M + c
        total += text_model[depth][index]
        if depth < top:
            depth += 1
        else:
            index %= keep
    return total / len(seq)


def short(job):
    """Test 2 for one author, stream and direction; share is the part of texts with a planted word."""
    author, family, direction, control, share, seed, runs = job
    rng, lines = random.Random(f"{job}"), []
    for pin, parts in G["texts"]:
        if pin.startswith(author) and len(parts) >= 5:
            seq = next(s for f, _, s, _ in streams(parts, control) if f == family)[1:][::direction]
            if rng.random() < share:
                while True:
                    other, words = rng.choice(G["texts"])
                    flat = [w for p in words for w in p]
                    at = rng.randrange(len(flat))
                    phrase = [c for w in flat[at:at + len(seq)] for c in w][:len(seq)]
                    if half(other) == half(pin) and len(phrase) == len(seq):
                        break
                seq = phrase
            lines.append((seq, G["text"][1 - half(pin)]))
    observed = sum(fit(s, m) for s, m in lines)
    n, total = 0, 0
    for _ in range(runs):
        value = 0
        for s, m in lines:
            rng.shuffle(s)
            value += fit(s, m)
        n += value >= observed
        total += value
    return dict(author=author, family=family, direction=direction, control=control, planted=share,
                texts=len(lines), observed=round(observed / len(lines), 4),
                chance=round(total / runs / len(lines), 4), p=(n + 1) / (runs + 1))


def main():
    G["texts"] = load(sys.argv[1])
    with pool() as workers:
        G["text"] = dict(workers.map(build_text, (0, 1)))
    _, models, _ = run.build_streams(False)
    G["streams"] = {False: models}
    chosen = [i for i, (_, parts) in enumerate(G["texts"]) if 10 <= len(parts) <= 400]
    with pool() as workers:
        rows = [r for out in workers.map(every, chosen, chunksize=8) for r in out]
    holm(rows)
    rows.sort(key=lambda r: (r["p"], -r["score"]))
    with open(HERE / "paragraphs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    out = dict(texts=len(chosen), streams=len(rows),
               at=[dict(p=q, streams=sum(r["p"] <= q for r in rows), expected=round(q * len(rows), 1))
                   for q in (.0005, .001, .005, .01, .05)], smallest_holm=min(r["holm"] for r in rows))
    print(out)
    for r in rows[:30]:
        print(r)
    signs = [(a, f, d) for a in ("BB", "BH") for f in "CD" for d in (1, -1)]
    with pool() as workers:
        power = list(workers.map(short, [(a, "C", 1, False, s, k, 199) for a in ("BB", "BH")
                                         for s in (.02, .05, .1, .2) for k in range(10)]))
        real = list(workers.map(short, [(*s, c, 0, 0, 1999) for c in (False, True) for s in signs]))
    tests = [r for r in real if not r["control"]]
    holm(tests)
    out["power"] = [dict(author=a, planted=s, found=sum(r["p"] < .05 / 8 for r in power
                                                        if r["author"] == a and r["planted"] == s), runs=10)
                    for a in ("BB", "BH") for s in (.02, .05, .1, .2)]
    out["test_2"] = real
    for r in out["power"] + real:
        print(r)
    (HERE / "paragraphs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
