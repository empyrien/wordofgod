"""Three tests on sentences and their author’s own explanations. Usage: python3 score.py COLLECTION [--power]"""
import csv, json, random, re, sys
from bisect import bisect_left
from collections import Counter, defaultdict
from extract import HERE, Path, inventory

N = 9999
VAL = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
VAL.update({"ة": 5, "پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ى": 10})
FOLD = str.maketrans({"ؤ": "و", "ئ": "ي", "ء": None, "ى": "ي", "ة": "ه", "پ": "ب", "چ": "ج", "ژ": "ز", "گ": "ك"})
norm = lambda t: " ".join(w for w in inventory.normalize(t).translate(FOLD).split())
bare = lambda w: w[2:] if w.startswith("ال") and len(w) > 4 else w
value = lambda t: sum(VAL.get(c, 0) for c in t)


def keys(term):
    w = [bare(x) for x in norm(term).split()]
    return {k for k in [*w, "".join(w)] if len(k) >= 3}


def streams(text):
    w = norm(text).split()
    a, z = "".join(x[0] for x in w), "".join(x[-1] for x in w)
    return [a, a[::-1], z, z[::-1]]


def numbers(sentence, puzzle):
    v = [value(w) for w in norm(sentence).split()]
    out = {sum(v[i:j]) for i in range(len(v)) for j in range(i + 1, len(v) + 1)}
    return out | ({value(norm(puzzle).replace(" ", ""))} if puzzle else set())


def key_numbers(term):
    w = norm(term).split()
    return {value("".join(w)), value("".join(map(bare, w)))} - {0}


fits_letters = lambda c, t: any(k in s for k in t["keys"] for s in c["streams"])
fits_numbers = lambda c, t: bool(c["numbers"] & t["values"])


def deal(cases, fits, rng, n=N):
    m = [[fits(c, t) for t in cases] for c in cases]
    got, order, hits, total = sum(m[i][i] for i in range(len(cases))), list(range(len(cases))), 0, 0
    for _ in range(n):
        rng.shuffle(order)
        s = sum(m[i][j] for i, j in enumerate(order))
        hits += s >= got; total += s
    return {"cases": len(cases), "fit": got, "expected": round(total / n, 2), "p": round((hits + 1) / (n + 1), 4),
            "which": [c["id"] for i, c in enumerate(cases) if m[i][i]]}


def corpus(folder):
    texts = {}
    for pin, _, raw in inventory.records(folder):
        texts[pin] = [norm(p) for p in inventory.paragraphs(raw)]
    return texts


def index(texts):
    grams = defaultdict(list)
    for pin, ps in texts.items():
        for i, p in enumerate(ps):
            w = p.split()
            for k in range(len(w) - 3):
                grams[tuple(w[k:k + 4])].append((pin, i))
    return grams


def source(sentence, own, texts, grams):
    w, best = norm(sentence).split(), (0, None, None)
    for k in range(len(w) - 3):
        for pin, i in grams.get(tuple(w[k:k + 4]), ()):
            if pin == own:
                continue
            p, n = f" {texts[pin][i]} ", 4
            while k + n < len(w) and f" {' '.join(w[k:k + n + 1])} " in p:
                n += 1
            if n > best[0]:
                best = (n, pin, i)
    return best


def load(reader):
    places = {r["id"]: r for r in csv.DictReader((HERE / "places.csv").open(encoding="utf-8"))}
    both = [{r["id"]: r for r in map(json.loads, (HERE / f"split-{k}.jsonl").read_text(encoding="utf-8").splitlines())} for k in (1, 2)]
    ids = [i for i in places if all(b.get(i, {}).get("case") for b in both)]
    runs = lambda t, n: {tuple(w[k:k + n]) for w in [norm(t).split()] for k in range(len(w) - n + 1)} | {norm(t)}
    marks = {i: [(runs(b[i]["sentence"], 5), runs(b[i]["explanation"], 6)) for b in both] for i in ids}
    kept = []
    for i in ids:
        if not any(a & b for j in kept for m, n in zip(marks[i], marks[j]) for a, b in zip(m, n)):
            kept.append(i)
    return [dict(both[reader - 1][i], text=places[i]["text"]) for i in kept], both, places


def main():
    folder = Path(sys.argv[1])
    texts = corpus(folder); grams = index(texts)
    df = Counter(w for ps in texts.values() for w in set(" ".join(ps).split()))
    size = {a: sorted((sum(map(len, ps)), pin) for pin, ps in texts.items() if pin.startswith(a)) for a in ("BB", "BH")}
    vocab = {}
    out = {}
    for reader in (1, 2):
        rng = random.Random(1863 + reader)
        cases, _, _ = load(reader)
        for c in cases:
            n, pin, par = source(c["sentence"], c["text"], texts, grams)
            c.update(source=pin, par=par, run=n)
            c["streams"] = streams(c["sentence"]) + (streams(texts[pin][par]) if pin else [])
            c["keys"], c["values"], c["numbers"] = keys(c["key"]), key_numbers(c["key"]), numbers(c["sentence"], c.get("puzzle"))
        if "--power" in sys.argv:
            res = {}
            for share in (.05, .1):
                k, found = max(1, round(share * len(cases))), [0, 0]
                for _ in range(200):
                    pick = set(rng.sample(range(len(cases)), k))
                    a = [dict(c, keys={c["streams"][0][:4]}) if i in pick and len(c["streams"][0]) >= 4 else c for i, c in enumerate(cases)]
                    b = [dict(c, values={rng.choice(sorted(c["numbers"]))}) if i in pick else c for i, c in enumerate(cases)]
                    found[0] += deal(a, fits_letters, rng, 199)["p"] < .0167
                    found[1] += deal(b, fits_numbers, rng, 199)["p"] < .0167
                res[share] = {"planted": k, "letters": found[0] / 200, "numbers": found[1] / 200}
            out[f"reader {reader}"] = {"cases": len(cases), **res}
            continue
        ranks, used = [], []
        for c in cases:
            if not c["source"]:
                continue
            words = {w for w in norm(c["explanation"]).split() if len(w) > 2 and df[w] < len(texts) / 10} - set(norm(c["sentence"]).split())
            if not words:
                continue
            a = c["source"][:2]; pool = size[a]; here = bisect_left(pool, (sum(map(len, texts[c["source"]])), c["source"]))
            near = sorted((abs(s - pool[here][0]), pin) for s, pin in pool[max(0, here - 60):here + 61] if pin not in (c["source"], c["text"]))[:50]
            for pin in [c["source"], *(p for _, p in near)]:
                if pin not in vocab:
                    vocab[pin] = set(" ".join(texts[pin]).split())
            score = lambda pin: len(words & vocab[pin]) / len(words)
            mine = score(c["source"]); other = [score(p) for _, p in near]
            ranks.append(([*other, mine], mine)); used.append((c["id"], c["source"], round(mine, 2), round(sum(other) / len(other), 2)))
        pct = lambda s, all_: (sum(x < s for x in all_) + .5 * sum(x == s for x in all_)) / len(all_)
        table = [[pct(x, a) for x in a] for a, _ in ranks]; got = sum(pct(m, a) for a, m in ranks)
        hits = sum(sum(rng.choice(t) for t in table) >= got - 1e-9 for _ in range(N))
        r = {"letters": deal(cases, fits_letters, rng), "numbers": deal(cases, fits_numbers, rng),
             "surroundings": {"cases": len(ranks), "mean rank": round(got / len(ranks), 3), "mean share": round(sum(u[2] for u in used) / len(used), 3),
                              "other texts": round(sum(u[3] for u in used) / len(used), 3), "p": round((hits + 1) / (N + 1), 4)}}
        top = 0
        for i, k in enumerate(sorted(r, key=lambda k: r[k]["p"])):
            top = max(top, min(1, r[k]["p"] * (3 - i))); r[k]["adjusted"] = round(top, 4)
        out[f"reader {reader}"] = r
        if reader == 1:
            with (HERE / "cases.csv").open("w", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh, lineterminator="\n"); w.writerow("id text source source_paragraph shared_run how sentence puzzle key explanation".split())
                for c in cases:
                    w.writerow([c["id"], c["text"], c["source"] or "", c["par"] + 1 if c["source"] else "", c["run"], c["how"], c["sentence"], c.get("puzzle") or "", c["key"], c["explanation"]])
    (HERE / ("power.json" if "--power" in sys.argv else "result.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
