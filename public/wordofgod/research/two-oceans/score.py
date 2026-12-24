"""Score the rule of two oceans. Usage: python3 score.py [--power]"""
import csv, json, random, sys
from collections import Counter
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
RULE = dict(G="M", D="A", W="O", P="L", B="F", U="N")
PLAIN = dict(G="T", D="Z", W="O", P="L", B="F", U="N")
DEALS = 99999


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as fh:
        return {r["id"]: r for r in csv.DictReader(fh)}


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b); pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return round(po, 3), round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def deal(want, got, rng, deals=DEALS):
    """Share of places with the predicted code, its mean when explanations are dealt out at random, and p."""
    real = sum(g.get(w, 0) for w, g in zip(want, got)); pool, above, mean = list(got), 0, 0
    for _ in range(deals):
        rng.shuffle(pool)
        s = sum(g.get(w, 0) for w, g in zip(want, pool)); above += s >= real - 1e-9; mean += s
    return real, mean / deals, (1 + above) / (1 + deals)


def main():
    t1, t2 = read("terms-1.csv"), read("terms-2.csv"); ids = sorted(t1)
    term = {i: t1[i]["code"] for i in ids if t1[i]["code"] == t2[i]["code"]}
    use = [i for i in ids if term.get(i, "X") != "X"]; want = [RULE[term[i]] for i in use]; rng = random.Random(654)
    out = {"explanations": len(ids), "term coding, agreement and kappa": kappa([t1[i]["code"] for i in ids], [t2[i]["code"] for i in ids]),
           "term codes agreed": Counter(term.values()), "places tested": len(use)}
    if "--power" in sys.argv:
        other = list("MAOLFNTSZ"); res = {}
        for share in (.3, .5, .7):
            won = 0
            for _ in range(200):
                got = [{w if rng.random() < share else rng.choice(other): 1} for w in want]
                won += deal(want, got, rng, 999)[2] <= .025
            res[f"rule right in {share:.0%}"] = won / 200
        out["power of test 1 at p = .025"] = res
        print(json.dumps(out, ensure_ascii=False, indent=1)); (HERE / "power.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); return
    e1, e2, place = read("meanings-1.csv"), read("meanings-2.csv"), read("places.csv")
    got = {}
    for i in ids:
        g = Counter()
        for e in (e1, e2): g[e[i]["code"]] += .5
        got[i] = dict(g)
    out["meaning coding, agreement and kappa"] = kappa([e1[i]["code"] for i in ids], [e2[i]["code"] for i in ids])

    def block(name, sel, deals=DEALS):
        w, g = [RULE[term[i]] for i in sel], [got[i] for i in sel]
        real, mean, p = deal(w, g, rng, deals)
        diff = [i for i in sel if RULE[term[i]] != PLAIN[term[i]]]
        r = [got[i].get(RULE[term[i]], 0) for i in diff]; q = [got[i].get(PLAIN[term[i]], 0) for i in diff]
        a, b = sum(x > y for x, y in zip(r, q)), sum(y > x for x, y in zip(r, q)); n = a + b
        sign = sum(comb(n, k) for k in range(a, n + 1)) / 2 ** n if n else 1
        ps = sorted((p, sign)); holm = {ps[0]: min(1, 2 * ps[0])}; holm[ps[1]] = max(holm[ps[0]], ps[1])
        out[name] = {"places": len(sel), "texts": len({place[i]["text"] for i in sel}), "right by the rule": real, "by chance": round(mean, 2), "p": round(p, 5), "adjusted p": round(holm[p], 5),
                     "rule and plain reading differ": len(diff), "only the rule right": a, "only the plain reading right": b, "sign p": round(sign, 5), "sign adjusted p": round(holm[sign], 5)}
    block("main test", use)
    block("without the Íqán", [i for i in use if place[i]["text"] != "BH00002"])
    first = {}
    for i in use: first.setdefault(place[i]["text"], i)
    block("one place per text", list(first.values()))
    second = lambda i: {e[i]["code2"] for e in (e1, e2)} | set(got[i])
    out["right if a second meaning counts"] = sum(RULE[term[i]] in second(i) for i in use)
    out["by term code"] = {c: dict(sum((Counter(got[i]) for i in use if term[i] == c), Counter())) for c in RULE}
    out["terms outside the rule"] = dict(sum((Counter(got[i]) for i in ids if term.get(i) == "X"), Counter()))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
