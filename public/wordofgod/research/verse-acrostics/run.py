"""First and last letters of the rhymed verses of the commentary on Joseph (INBA 3), scored against random orders.

Usage:
  python3 run.py inba3.txt COLLECTION --power   # before the real streams are scored
  python3 run.py inba3.txt COLLECTION --score
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import json
import multiprocessing
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acrostics"))
sys.path.insert(0, str(HERE.parent / "forty-two-verses"))
import census
import qa_parse as q
from streams import ABJAD, CODE, M, ORDER, background, counts, decoders, half, load, model, pick, scan, show, words_of

SHUFFLES = 999
FAMILIES = ("VF", "VW", "VL")
LENGTHS = (12, 16, 20, 25, 30, 40)
G = {}


def rhymed_verses(path):
    """(chapter, [(verse number within the chapter, text)]) with invocation, Joseph verse and letters left out."""
    q.SRC = Path(path)
    out = []
    for ch in q.load():
        segs, _ = q.segments(ch)
        texts = [s["text"] for s in segs if census.plain(s["text"])]
        filled = [census.plain(t) for t in texts]
        letters = next((i for i, t in enumerate(filled[:6])
                        if i and census.LETTERS.match(t) and not t.startswith("بسم")), None)
        skip = letters + 1 if letters is not None else 2
        out.append((ch["n"], [(k + 1, texts[k]) for k in range(skip, len(texts))]))
    return out


WA = {CODE["و"], CODE["ف"]}


def letter(text, family, control):
    words = [w for w in words_of(text) if len(w) > 1]
    if not words:
        return None
    if family == "VL":
        return pick(words[-1], -2 if control else -1)
    w = words[0]
    if family == "VW" and w[0] in WA and len(w) - 1 >= 3:
        w = w[1:]
    return pick(w, 1 if control else 0)


def chapter_streams(chapters, family, control):
    """For each chapter, the letters and their (chapter, verse) places."""
    out = []
    for n, verses in chapters:
        row = [(letter(t, family, control), (n, v)) for v, t in verses]
        row = [(c, p) for c, p in row if c is not None]
        out.append(([c for c, _ in row], [p for _, p in row]))
    return out


def models(collection):
    """Text model and paragraph stream models from the odd half of the collection."""
    texts = [parts for pin, parts in load(collection) if half(pin) == 1]
    text_model = model(counts(([c for p in parts for w in p for c in w] for parts in texts), ORDER), ORDER)
    streams = {}
    for kind, place in (("first", 0), ("first-control", 1), ("last", -1), ("last-control", -2)):
        seqs = [[pick(p[0] if place >= 0 else p[-1], place) for p in parts] for parts in texts]
        for direction in (1, -1):
            streams[kind, direction] = model(counts((s[::direction] for s in seqs), 3), 3)
    return text_model, streams


def kind_of(family, control):
    return ("last" if family == "VL" else "first") + ("-control" if control else "")


def best(seq, kind):
    """Best stretch over two directions and six decodings: (score, direction, decoding, start, end)."""
    top = (0.0, 1, "plain", 0, 0)
    for direction in (1, -1):
        line = seq[::direction]
        base = background(line, G["streams"][kind, direction])
        for keyed in (False, True):
            for name, maps in decoders(keyed):
                s, a, b = scan(line, base, G["text"], maps)
                if s > top[0]:
                    top = (s, direction, name, a, b)
    return top


def null_book(job):
    family, control, seed = job
    rng = random.Random(f"book{family}{control}{seed}")
    chapters = G["streams_of"][family, control]
    kind = kind_of(family, control)
    out = []
    for _ in range(SHUFFLES):
        seq = []
        for letters, _ in chapters:
            part = letters[:]
            rng.shuffle(part)
            seq.extend(part)
        out.append(best(seq, kind)[0])
    return (family, control), out


def null_chapter(job):
    family, control, index, shuffles = job
    rng = random.Random(f"chapter{family}{control}{index}{shuffles}")
    letters = G["streams_of"][family, control][index][0]
    kind = kind_of(family, control)
    real = best(letters, kind) if G.get("score") else None
    out = []
    for _ in range(shuffles):
        part = letters[:]
        rng.shuffle(part)
        out.append(best(part, kind)[0])
    return (family, control, index), out, real


def plant_book(job):
    length, noise, seed = job
    rng = random.Random(f"plant{length}{noise}{seed}")
    chapters = G["streams_of"]["VF", False]
    need = G["need_book"]
    found = 0
    for _ in range(200):
        seq = []
        for letters, _ in chapters:
            part = letters[:]
            rng.shuffle(part)
            seq.extend(part)
        phrase = rng.choice(G["phrases"][length])
        phrase = [rng.randrange(M) if rng.random() < noise else c for c in phrase]
        at = rng.randrange(len(seq) - length + 1)
        seq[at:at + length] = phrase
        s, direction, _, a, b = best(seq, "first")
        if direction == -1:
            a, b = len(seq) - b, len(seq) - a
        found += s >= need and a < at + length and b > at
    return dict(test=1, length=length, noise=noise, found=found, runs=200)


def plant_chapter(job):
    length, noise, seed = job
    rng = random.Random(f"plantch{length}{noise}{seed}")
    chapters = G["streams_of"]["VF", False]
    usable = [i for i, (letters, _) in enumerate(chapters) if len(letters) >= length]
    found = 0
    for _ in range(200):
        i = rng.choice(usable)
        part = chapters[i][0][:]
        rng.shuffle(part)
        phrase = rng.choice(G["phrases"][length])
        phrase = [rng.randrange(M) if rng.random() < noise else c for c in phrase]
        at = rng.randrange(len(part) - length + 1)
        part[at:at + length] = phrase
        s, direction, _, a, b = best(part, "first")
        if direction == -1:
            a, b = len(part) - b, len(part) - a
        found += s >= G["need_chapter"][i] and a < at + length and b > at
    return dict(test=2, length=length, noise=noise, found=found, runs=200, chapters=len(usable))


def pool():
    return ProcessPoolExecutor(16, mp_context=multiprocessing.get_context("fork"))


def quantile(values, share):
    values = sorted(values)
    return values[min(len(values) - 1, int(share * len(values)))]


def phrases(collection, rng):
    texts = [parts for pin, parts in load(collection) if half(pin) == 1]
    out = {}
    for length in LENGTHS:
        bank = []
        while len(bank) < 500:
            flat = [w for p in rng.choice(texts) for w in p]
            if not flat:
                continue
            at = rng.randrange(len(flat))
            phrase = [c for w in flat[at:at + length] for c in w][:length]
            if len(phrase) == length:
                bank.append(phrase)
        out[length] = bank
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("transcription")
    parser.add_argument("collection")
    parser.add_argument("--power", action="store_true")
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    chapters = rhymed_verses(args.transcription)
    G["streams_of"] = {(f, c): chapter_streams(chapters, f, c) for f in FAMILIES for c in (False, True)}
    G["text"], G["streams"] = models(args.collection)
    sizes = {f"{f}{'-control' if c else ''}": sum(len(x[0]) for x in v) for (f, c), v in G["streams_of"].items()}
    print("letters", sizes, flush=True)
    jobs = [(f, c, s) for f in FAMILIES for c in (False, True) for s in range(1)]
    with pool() as workers:
        book_null = dict(workers.map(null_book, jobs))
    if args.power:
        G["phrases"] = phrases(args.collection, random.Random("phrases"))
        G["need_book"] = quantile(book_null["VF", False], 1 - .05 / 3)
        with pool() as workers:
            chapter_null = {k[2]: v for k, v, _ in workers.map(
                null_chapter, [("VF", False, i, SHUFFLES) for i in range(len(chapters))])}
        G["need_chapter"] = {i: quantile(v, .99) for i, v in chapter_null.items()}
        with pool() as workers:
            rows = list(workers.map(plant_book, [(n, e, 1) for n in LENGTHS for e in (0, .1)]))
            rows += list(workers.map(plant_chapter, [(n, e, 1) for n in LENGTHS[:5] for e in (0, .1)]))
        out = dict(letters=sizes, book_threshold=round(G["need_book"], 2),
                   book_null_mean={f"{f}{'-control' if c else ''}": round(sum(v) / len(v), 2)
                                   for (f, c), v in book_null.items()}, rows=rows)
        (HERE / "power.json").write_text(json.dumps(out, indent=1) + "\n")
        for r in rows:
            print(r)
    if args.score:
        G["score"] = True
        result = dict(letters=sizes, test1=[], test2=[])
        for f in FAMILIES:
            for c in (False, True):
                seq = [x for letters, _ in G["streams_of"][f, c] for x in letters]
                places = [p for _, ps in G["streams_of"][f, c] for p in ps]
                s, direction, name, a, b = best(seq, kind_of(f, c))
                null = book_null[f, c]
                p = (1 + sum(v >= s for v in null)) / (1 + len(null))
                line = seq[::direction]
                maps = dict(decoders(False) + decoders(True))[name]
                spots = places[::direction]
                result["test1"].append(dict(
                    family=f, control=c, score=round(s, 2), null_mean=round(sum(null) / len(null), 2),
                    p=round(p, 4), direction=direction, decoding=name, letters=b - a,
                    start=spots[a] if b > a else None, end=spots[b - 1] if b > a else None,
                    reading=show(maps[n % len(maps)][line[n]] for n in range(a, b))))
        real = [r for r in result["test1"] if not r["control"]]
        order = sorted(real, key=lambda r: r["p"])
        running = 0
        for k, r in enumerate(order):
            running = max(running, min(1, (len(order) - k) * r["p"]))
            r["holm_p"] = round(running, 4)
        with pool() as workers:
            jobs = [(f, c, i, SHUFFLES) for f in FAMILIES for c in (False, True) for i in range(len(chapters))]
            chapter_rows = list(workers.map(null_chapter, jobs, chunksize=8))
        again = []
        for (f, c, i), null, top in chapter_rows:
            s = top[0]
            p = (1 + sum(v >= s for v in null)) / (1 + len(null))
            result["test2"].append(dict(family=f, control=c, chapter=chapters[i][0], verses=len(G["streams_of"][f, c][i][0]),
                                        score=round(s, 2), p=round(p, 4)))
            if p <= .002:
                again.append((f, c, i, 9999))
        if again:
            with pool() as workers:
                for (f, c, i), null, top in workers.map(null_chapter, again):
                    p = (1 + sum(v >= top[0] for v in null)) / (1 + len(null))
                    row = next(r for r in result["test2"] if (r["family"], r["control"], r["chapter"]) == (f, c, chapters[i][0]))
                    row["p_9999"] = round(p, 5)
                    row["holm_p"] = round(min(1, 333 * p), 4)
        summary = []
        from math import comb
        for f in FAMILIES:
            for c in (False, True):
                rows = [r for r in result["test2"] if r["family"] == f and r["control"] == c]
                k = sum(r["p"] <= .01 for r in rows)
                n = len(rows)
                tail = sum(comb(n, j) * .01 ** j * .99 ** (n - j) for j in range(k, n + 1))
                summary.append(dict(family=f, control=c, chapters=n, at_or_below_01=k, expected=round(.01 * n, 2),
                                    binomial_p=round(tail, 4)))
        result["test2_summary"] = summary
        (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
        print(json.dumps(result["test1"], ensure_ascii=False, indent=1))
        print(json.dumps(summary, indent=1))
        with open(HERE / "chapters.csv", "w", newline="", encoding="utf-8") as handle:
            w = csv.DictWriter(handle, fieldnames=["family", "control", "chapter", "verses", "score", "p", "p_9999", "holm_p"],
                               lineterminator="\n")
            w.writeheader()
            w.writerows(result["test2"])
        with open(HERE / "streams.csv", "w", newline="", encoding="utf-8") as handle:
            w = csv.writer(handle, lineterminator="\n")
            w.writerow(["chapter", "VF", "VW", "VL"])
            for i, (n, _) in enumerate(chapters):
                w.writerow([n] + [show(G["streams_of"][f, False][i][0]) for f in FAMILIES])


if __name__ == "__main__":
    main()
