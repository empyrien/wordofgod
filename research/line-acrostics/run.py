"""First and last letters of manuscript lines and pages, scored against other line breaks and other orders.

Usage:
  python3 run.py SOURCES COLLECTION --power   # before the real streams are scored
  python3 run.py SOURCES COLLECTION --score
SOURCES holds the plain-text exports of the Afnan Library's typed volumes, named as in VOLUMES.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acrostics"))
from streams import M, ORDER, background, counts, decoders, half, load, model, scan, show, words_of

VOLUMES = {
    "INBA 1": "ya-source-Panj-INBA001.txt", "INBA 3": "inba3.txt", "INBA 29": "inba29.txt", "INBA 49": "inba49.txt",
    "INBA 53": "ya-source-053.txt", "INBA 62": "inba62-cache.txt", "INBA 67": "ya-source-067.txt",
    "INBA 69": "inba69.txt", "INBA 82": "ya-source-082.txt", "INBA 86": "ya-source-086.txt", "INBA 91": "ya-source-091.txt",
}
FAMILIES = ("LF", "LL", "PF", "PL")
LENGTHS = (12, 16, 20, 25, 30, 40)
PAGE = re.compile(r"^\W*(?:ص|صفحه|صفحة)\s*([\d٠-٩۰-۹]+)\W*$")
READINGS = [(d, name, maps) for d in (1, -1) for keyed in (False, True) for name, maps in decoders(keyed)]
SHUFFLES, AGAIN = 1999, 19999
G = {}


def pages_of(path):
    """[(page number, [line as a list of words])], from the first numbered page."""
    out = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        mark = PAGE.match(line.strip())
        if mark:
            if int(mark[1]) > 0:
                out.append((int(mark[1]), []))
            continue
        words = words_of(line)
        if words and out:
            out[-1][1].append(words)
    return [(n, lines) for n, lines in out if lines]


def letter(words, family, control):
    """Edge letter of a unit (a list of words); the control is the letter next to it."""
    if family[1] == "F":
        flat = [c for w in words[:2] for c in w]
        return flat[min(int(control), len(flat) - 1)]
    flat = [c for w in words[-2:] for c in w]
    return flat[max(-1 - int(control), -len(flat))]


def units(volume, family):
    if family[0] == "L":
        return [line for _, lines in volume for line in lines]
    return [[w for line in lines for w in line] for _, lines in volume]


def blocks(volume, family):
    """Sizes of the groups within which the real letters are reordered."""
    return [len(lines) for _, lines in volume] if family[0] == "L" else [len(volume)]


def elsewhere(words, sizes, family, control, rng):
    sizes = sizes[:]
    rng.shuffle(sizes)
    out, at = [], 0
    for n in sizes:
        out.append(letter(words[at:at + n], family, control))
        at += n
    return out


def reordered(real, groups, rng):
    out, at = [], 0
    for n in groups:
        part = real[at:at + n]
        rng.shuffle(part)
        out.extend(part)
        at += n
    return out


def prepare(volumes):
    for name, volume in volumes.items():
        for family in FAMILIES:
            parts = units(volume, family)
            words, sizes = [w for u in parts for w in u], [len(u) for u in parts]
            for control in (False, True):
                rng = random.Random(f"background{name}{family}{control}")
                samples = [elsewhere(words, sizes, family, control, rng) for _ in range(20)]
                G[name, family, control] = dict(
                    real=[letter(u, family, control) for u in parts], words=words, sizes=sizes, groups=blocks(volume, family),
                    base={d: model(counts((s[::d] for s in samples), 3), 3) for d in (1, -1)})


def best(seq, base):
    top = (0.0, 1, "plain", 0, 0)
    lines = {d: (seq[::d], background(seq[::d], base[d])) for d in (1, -1)}
    for d, name, maps in READINGS:
        s, a, b = scan(*lines[d], G["text"], maps)
        if s > top[0]:
            top = (s, d, name, a, b)
    return top


def null(job):
    key, kind, start, stop = job
    s, out = G[key], []
    for i in range(start, stop):
        rng = random.Random(f"{key}{kind}{i}")
        seq = (elsewhere(s["words"], s["sizes"], key[1], key[2], rng) if kind == "elsewhere"
               else reordered(s["real"], s["groups"], rng))
        out.append(best(seq, s["base"])[0])
    return key, kind, out


def plant(job):
    family, length, noise, run = job
    rng = random.Random(f"plant{job}")
    name = rng.choice([v for v in VOLUMES if len(G[v, family, False]["sizes"]) > length])
    s = G[name, family, False]
    seq = elsewhere(s["words"], s["sizes"], family, False, rng)
    phrase = [rng.randrange(M) if rng.random() < noise else c for c in rng.choice(G["phrases"][length])]
    at = rng.randrange(len(seq) - length + 1)
    seq[at:at + length] = phrase
    score, d, _, a, b = best(seq, s["base"])
    if d == -1:
        a, b = len(seq) - b, len(seq) - a
    return job, score >= G["need"][name, family] and a < at + length and b > at


def phrases(texts, rng):
    out = {}
    for length in LENGTHS:
        bank = []
        while len(bank) < 500:
            flat = [w for p in rng.choice(texts) for w in p]
            at = rng.randrange(len(flat))
            phrase = [c for w in flat[at:at + length] for c in w][:length]
            if len(phrase) == length:
                bank.append(phrase)
        out[length] = bank
    return out


def nulls(keys, kinds, first, last):
    step = 100
    jobs = [(k, kind, i, min(i + step, last)) for k in keys for kind in kinds for i in range(first, last, step)]
    out = {}
    with ProcessPoolExecutor(16, mp_context=multiprocessing.get_context("fork")) as workers:
        for key, kind, values in workers.map(null, jobs):
            out.setdefault((key, kind), []).extend(values)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sources", type=Path)
    parser.add_argument("collection")
    parser.add_argument("--power", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    volumes = {name: pages_of(args.sources / file) for name, file in VOLUMES.items()}
    texts = load(args.collection)
    G["text"] = model(counts(([c for p in parts for w in p for c in w] for pin, parts in texts if half(pin) == 1), ORDER), ORDER)
    prepare(volumes)
    keys = [(v, f, c) for v in VOLUMES for f in FAMILIES for c in (False, True)]
    if args.power:
        about = [dict(volume=n, sha256=sha256((args.sources / VOLUMES[n]).read_bytes()).hexdigest(), pages=len(v),
                      lines=sum(len(x) for _, x in v)) for n, v in volumes.items()]
        some = [(v, f, False) for v in VOLUMES for f in ("LF", "PF")]
        tables = nulls(some, ["elsewhere"], 0, SHUFFLES)
        G["need"] = {k[:2]: sorted(v)[int((1 - .05 / 44) * len(v))] for (k, _), v in tables.items()}
        G["phrases"] = phrases([parts for pin, parts in texts if half(pin) == 0], random.Random("phrases"))
        jobs = [(f, n, e, r) for f in ("LF", "PF") for n in LENGTHS for e in (0, .1) for r in range(400)]
        found = {}
        with ProcessPoolExecutor(16, mp_context=multiprocessing.get_context("fork")) as workers:
            for job, hit in workers.map(plant, jobs, chunksize=20):
                found[job[:3]] = found.get(job[:3], 0) + hit
        rows = [dict(family=f, length=n, noise=e, found=v, runs=400) for (f, n, e), v in found.items()]
        (HERE / "power.json").write_text(json.dumps(dict(
            volumes=about, thresholds={" ".join(k): round(v, 2) for k, v in G["need"].items()}, rows=rows), indent=1) + "\n")
        for r in about + rows:
            print(r)
    if args.score:
        tables = nulls(keys, ["elsewhere", "order"], 0, SHUFFLES)
        tops = {k: best(G[k]["real"], G[k]["base"]) for k in keys}

        def chances(k, source):
            return {kind: (1 + sum(v >= tops[k][0] for v in source[k, kind])) / (1 + len(source[k, kind]))
                    for kind in ("elsewhere", "order")}

        ps = {k: chances(k, tables) for k in keys}
        low = [k for k in keys if max(ps[k].values()) <= .005]
        if low:
            more = nulls(low, ["elsewhere", "order"], SHUFFLES, AGAIN)
            for k in low:
                ps[k] = chances(k, {(k, kind): tables[k, kind] + more[k, kind] for kind in ("elsewhere", "order")})
        rows = []
        for k in keys:
            score, d, name, a, b = tops[k]
            s = G[k]
            spots = [n for n, lines in volumes[k[0]] for _ in (lines if k[1][0] == "L" else [0])][::d]
            line, maps = s["real"][::d], next(m for e, n, m in READINGS if (e, n) == (d, name))
            rows.append(dict(volume=k[0], family=k[1], control=k[2], letters=len(line), score=round(score, 2),
                             p_elsewhere=round(ps[k]["elsewhere"], 5), p_order=round(ps[k]["order"], 5),
                             p=round(max(ps[k].values()), 5), holm_p="", direction=d, decoding=name, stretch=b - a,
                             from_page=spots[a] if b > a else "", to_page=spots[b - 1] if b > a else "",
                             reading=show(maps[n % len(maps)][line[n]] for n in range(a, b))))
        running = 0
        real = sorted((r for r in rows if not r["control"]), key=lambda r: r["p"])
        for i, r in enumerate(real):
            running = max(running, min(1, (len(real) - i) * r["p"]))
            r["holm_p"] = round(running, 4)
        with open(HERE / "streams.csv", "w", newline="", encoding="utf-8") as handle:
            w = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        for r in sorted(rows, key=lambda r: r["p"])[:16]:
            print({k: r[k] for k in ("volume", "family", "control", "score", "p_elsewhere", "p_order", "holm_p", "direction",
                                     "decoding", "stretch", "from_page", "to_page", "reading")})
        for c in (False, True):
            v = [r["p"] for r in rows if r["control"] == c]
            print("control" if c else "real", "at .05:", sum(p <= .05 for p in v), "of", len(v), "median", sorted(v)[len(v) // 2])


if __name__ == "__main__":
    main()
