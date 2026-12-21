"""Independent checks: python3 check.py COLLECTION

1. No text family or block lies in both halves, and no masked word is left in the vocabulary.
2. The shortcut that leaves tablets out of a fit equals a new fit without them, for six held-out tablets.
   The new fit is solved by plain conjugate gradients in Python, without kernel.c. A third fit also relearns the
   vocabulary and word weights without them.
3. The published counts follow from the published rows.
"""
import csv, json, math, random, sys
from collections import Counter
from statistics import median

sys.dont_write_bytecode = True
import common as C, dating as T, model as M, words as W  # noqa: E402
from inclusion import assert_separate  # noqa: E402


def plain_fit(bags, y, bag, vocabulary, mu=None):
    """Ridge regression on the words themselves, by conjugate gradients on (X X' + ridge) a = y − mean."""
    def vec(b):
        v = {w: (1 + math.log(n)) * vocabulary.idf[vocabulary.index[w]] for w, n in b.items() if w in vocabulary.index}
        s = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / s for w, x in v.items()}
    X = [vec(b) for b in bags]; mu = sum(y) / len(y) if mu is None else mu; r = [v - mu for v in y]; a = [0.0] * len(y); p = r[:]; rr = sum(v * v for v in r)
    def times(a):
        w = Counter()
        for x, c in zip(X, a):
            for k, v in x.items(): w[k] += c * v
        return [sum(v * w[k] for k, v in x.items()) + T.RIDGE * c for x, c in zip(X, a)], w
    for _ in range(400):
        q, _w = times(p); al = rr / sum(u * v for u, v in zip(p, q)); a = [u + al * v for u, v in zip(a, p)]; r = [u - al * v for u, v in zip(r, q)]
        new = sum(v * v for v in r)
        if new < 1e-14: break
        p = [u + new / rr * v for u, v in zip(r, p)]; rr = new
    w = times(a)[1]
    return mu + sum(v * w[k] for k, v in vec(bag).items())


def main(folder):
    rows, sp = C.tablets(folder), T.split(); texts = T.Texts(rows)
    dev = [p for p in sp if sp[p]["half"] == "dev"]; held = [p for p in sp if sp[p]["half"] == "test"]
    assert {p: v[0] for p, v in C.split(rows).items()} == {p: sp[p]["half"] for p in sp}
    assert_separate(set(dev), set(held)); assert not {sp[p]["block"] for p in dev} & {sp[p]["block"] for p in held}
    fit = T.Fit(rows, texts, dev, lambda p: rows[p]["t"], lambda p: sp[p]["block"])
    assert not (W.MONTH | W.NUMBER) & set(fit.vocabulary.index) and not any(any(c.isdigit() for c in w) for w in fit.vocabulary.index)
    print("halves separate, vocabulary masked:", len(fit.vocabulary.index), "words and pairs")
    saved = {r["pin"]: float(r["score"]) for r in T.csv.DictReader(open(C.HERE / "test.csv", encoding="utf-8"))}
    bags = [W.grams(texts[p], T.GRAMS) for p in dev]; shift = []
    for p in random.Random(7).sample(held, 6):
        s = fit.leave(p); keep = [i for i in range(fit.n) if i not in s]; short = fit.score([p])[p][0]; g = W.grams(texts[p], T.GRAMS)
        y = [fit.y[i] for i in keep]                   # the shortcut keeps the training mean of the full fit
        full = plain_fit([bags[i] for i in keep], y, g, fit.vocabulary, fit.ridge.mean); assert abs(full - short) < 1e-3
        again = plain_fit([bags[i] for i in keep], y, g, M.Words([bags[i] for i in keep], T.LEAST))
        shift.append(abs(again - short)); assert abs(short - saved[p]) < .0051
        print(p, "left out", len(s), "| saved", saved[p], "| shortcut", round(short, 4), "| new fit", round(full, 4), "| everything relearned", round(again, 4))
    print("largest change when everything is relearned:", round(max(shift), 3), "years")
    ap = json.loads((C.HERE / "applied.json").read_text(encoding="utf-8")); read = lambda n: list(csv.DictReader(open(C.HERE / n, encoding="utf-8")))
    a, b = read("predictions.csv"), read("withheld.csv")
    assert len(a) + len(b) == ap["undated"] and Counter(r["reason"] for r in b) == ap["withheld"]
    assert all(float(r["low"]) <= float(r["estimate"]) <= float(r["high"]) and float(r["width"]) <= T.WIDEST for r in a)
    t = read("test.csv"); j = json.loads((C.HERE / "test.json").read_text(encoding="utf-8"))
    assert abs(median(abs(float(r["score"]) - float(r["year"])) for r in t) - j["wording"]["median"]) < .011
    print("counts agree:", len(a), "published,", len(b), "withheld")


if __name__ == "__main__":
    main(sys.argv[1])
