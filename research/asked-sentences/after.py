"""Checks made after the tests. Usage: python3 after.py COLLECTION"""
import csv, json, random, sys
from collections import Counter
from score import HERE, N, Path, corpus, fits_letters, index, keys, load, norm, source, streams

texts = corpus(Path(sys.argv[1])); grams = index(texts)
df = Counter(w for ps in texts.values() for w in set(" ".join(ps).split()))
vocab = lambda pin: set(" ".join(texts[pin]).split())
rng, out = random.Random(19), {}
run = lambda t, n: {tuple(w[k:k + n]) for w in [norm(t).split()] for k in range(len(w) - n + 1)}
for reader in (1, 2):
    cases, both, _ = load(reader)
    _out = {"cases": len(cases), "how": dict(Counter(c["how"] for c in cases))}
    use = []
    for c in cases:
        n, pin, par = source(c["sentence"], c["text"], texts, grams)
        if not pin:
            continue
        words = {w for w in norm(c["explanation"]).split() if len(w) > 2 and df[w] < len(texts) / 10} - set(norm(c["sentence"]).split())
        if words:
            use.append((c, pin, words, bool(run(c["explanation"], 5) & run(" ".join(texts[pin]), 5))))
    for name, part in {"all": use, "source does not share the explanation": [u for u in use if not u[3]],
                       "source is not the Aqdas": [u for u in use if u[1] != "BH00001" and not u[3]],
                       "source is the Aqdas": [u for u in use if u[1] == "BH00001"]}.items():
        # deal the explanations among the sources: controls for the length, language and author of each source
        v = {u[1]: vocab(u[1]) for u in part}
        m = [[len(b[2] & v[a[1]]) / len(b[2]) for b in part] for a in part]
        k, order, hits, tot = len(part), list(range(len(part))), 0, 0
        got = sum(m[i][i] for i in range(k))
        for _ in range(N):
            rng.shuffle(order); s = sum(m[i][j] for i, j in enumerate(order)); hits += s >= got - 1e-9; tot += s
        _out[name] = {"cases": k, "share": round(got / k, 3), "dealt": round(tot / N / k, 3), "p": round((hits + 1) / (N + 1), 4)}
    out[f"reader {reader}"] = _out
    out[f"fits {reader}"] = [[c["id"], k, s] for c in cases for k in sorted(keys(c["key"])) for s in streams(c["sentence"]) + (lambda x: streams(texts[x[1]][x[2]]) if x[1] else [])(source(c["sentence"], c["text"], texts, grams)) if k in s]
a, b = load(1)[0], load(2)[0]
out["both readers: letters"] = [x["id"] for x, y in zip(a, b) if x["how"] == y["how"] == "letters"]
out["either reader: letters"] = [x["id"] for x, y in zip(a, b) if "letters" in (x["how"], y["how"])]
k, n = len(out["both readers: letters"]), len(a)
from math import comb
cdf = lambda p: sum(comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k + 1))
lo, hi = k / n, 1.0
for _ in range(60):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if cdf(mid) > .05 else (lo, mid)
out["share"] = {"letters": k, "cases": n, "upper 95%": round(hi, 3)}
out["same kind"] = sum(x["how"] == y["how"] for x, y in zip(a, b))
for f in ("fits 1", "fits 2"):
    out[f] = [[i, k, s[:max(0, s.find(k)) + len(k)][-30:]] for i, k, s in out[f]]
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
places = {r["id"]: r for r in csv.DictReader((HERE / "places.csv").open(encoding="utf-8"))}
with (HERE / "answers.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow("id text paragraph sentence key how_1 how_2 note link".split())
    for x, y in zip(a, b):
        p = places[x["id"]]; w.writerow([x["id"], p["text"], p["paragraph"], x["sentence"], x["key"], x["how"], y["how"], x["note"], p["link"]])
