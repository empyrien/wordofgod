"""Looked at after the test, so none of it counts toward the result: python3 after.py COLLECTION

Writes after.json and trends.csv (words that rise and fall).
"""
import json, random, re, sys
from collections import Counter, defaultdict
from statistics import median

sys.dont_write_bytecode = True
import common as C, dating as T, words as W  # noqa: E402


def main(folder):
    rows, sp = C.tablets(folder), T.split(); texts = T.Texts(rows); r2 = lambda x: round(x, 2)
    dev = [p for p in sp if sp[p]["half"] == "dev"]; held = [p for p in sp if sp[p]["half"] == "test"]
    when, block = (lambda p: rows[p]["t"]), (lambda p: sp[p]["block"]); out = {}
    fit = T.Dater(rows, texts, dev, when, block).calibrate()

    # 1. leave out every training tablet close in time as well
    k = T.M.gram(fit.vocabulary.rows([fit.bag(p) for p in held]), fit.x, len(fit.vocabulary.index)); near = {}
    for months in (0, 3, 6, 12):
        e, c = [], []
        for j, p in enumerate(held):
            s = fit.leave(p) | {i for i in range(fit.n) if abs(fit.y[i] - when(p)) < months / 12}
            v, _ = fit.ridge.predict(k[j * fit.n:(j + 1) * fit.n], s); e.append(abs(v - when(p)))
            c.append(abs(median(fit.y[i] for i in range(fit.n) if i not in s) - when(p)))
        near[months] = dict(median=r2(median(e)), mean=r2(sum(e) / len(e)), constant=r2(median(c)))
    out["nothing_within_months"] = near

    # 2. held-out tablets cut to their first 80 or 40 words
    cut = {}
    for size in (80, 40):
        short = {p: texts[p][:size] for p in held if len(texts[p]) >= size}
        kk = T.M.gram(fit.vocabulary.rows([W.grams(short[p], T.GRAMS) for p in short]), fit.x, len(fit.vocabulary.index)); e, inside, width = [], 0, []
        for j, p in enumerate(short):
            s = fit.leave(p); v, _ = fit.ridge.predict(kk[j * fit.n:(j + 1) * fit.n], s); g, lo, hi = fit.interval(v, size, s)
            e.append(abs(g - when(p))); inside += lo <= when(p) <= hi; width.append(hi - lo)
        cut[size] = dict(tablets=len(short), median=r2(median(e)), coverage=round(inside / len(short), 3), width=r2(median(width)))
    out["cut_short"] = cut

    # 3. error by true year and by estimate, held-out half
    test = T.csv.DictReader(open(C.HERE / "test.csv", encoding="utf-8")); test = list(test)
    out["by_true_year"] = {y: dict(tablets=len(v), estimate=r2(median(float(r["estimate"]) for r in v)), inside=sum(int(r["inside"]) for r in v))
                           for y in range(C.FIRST, C.LAST + 1) for v in [[r for r in test if int(r["date"][:4]) == y]] if v}
    def corr(v):
        a, b = [float(r["estimate"]) for r in v], [float(r["year"]) for r in v]; ma, mb = sum(a) / len(a), sum(b) / len(b)
        return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5, 2)
    out["correlation"] = {"all": corr(test), "1302-1307": corr([r for r in test if 1302 <= int(r["date"][:4]) <= 1307])}
    out["median_estimate_1308_1309"] = r2(median(float(r["estimate"]) for r in test if int(r["date"][:4]) >= 1308))
    out["BH00362"] = {k_: r2(v) for k_, v in fit.date(["BH00362"])["BH00362"].items()}      # a plain date that disagrees with the text
    ok = [r for r in test if not r["withheld"]]
    out["publishable_by_estimate"] = {f"{a}-{a + 2}": dict(tablets=len(v), coverage=round(sum(int(r["inside"]) for r in v) / len(v), 3), blocks=len({r["block"] for r in v}))
                                      for a in range(1290, 1311, 3) for v in [[r for r in ok if a <= float(r["estimate"]) < a + 3]] if v}

    rng, by = random.Random(20261221), defaultdict(list)
    for r in ok: by[r["block"]].append(int(r["inside"]))
    bs = [(len(v), sum(v)) for v in by.values()]; res = []
    for _ in range(9999):
        x = rng.choices(bs, k=len(bs)); res.append(sum(b for _, b in x) / sum(a for a, _ in x))
    res.sort(); out["publishable_coverage_by_resampled_blocks"] = dict(blocks=len(bs), low=round(res[249], 3), high=round(res[9749], 3))
    out["publishable_by_true_year"] = {f"{a}-{b}": dict(tablets=len(v), inside=sum(int(r["inside"]) for r in v)) for a, b in ((1290, 1291), (1292, 1306), (1307, 1307), (1308, 1309)) for v in [[r for r in ok if a <= int(r["date"][:4]) <= b]]}

    # 4. «1307 ?» against tablets plainly dated 1304 to 1307, all scored out of block by the full fit
    full = T.Fit(rows, texts, sorted(sp), when, block)
    q = {y: [p for p in rows if rows[p]["kind"] == "query" and rows[p]["y"] == y and not rows[p]["m"]] for y in (1304, 1305, 1306, 1307)}
    s = full.score([p for v in q.values() for p in v] + [p for p in sp if rows[p]["y"] in q])
    five = lambda ps: [r2(sorted(s[p][0] for p in ps)[int(len(ps) * f)]) for f in (.1, .25, .5, .75, .9)]
    out["score_quantiles"] = {f"{y}{m}": dict(tablets=len(ps), quantiles=five(ps)) for y in q for m, ps in (("", [p for p in sp if rows[p]["y"] == y]), (" ?", q[y]))}
    vol = defaultdict(list)
    for p in q[1307]:
        for v in rows[p]["codices"]: vol[v].append(p)
    out["1307?_by_volume"] = {v: dict(tablets=len(ps), median=five(ps)[2]) for v, ps in sorted(vol.items(), key=lambda x: -len(x[1]))[:8]}

    # 5. undated records whose place in the cataloguer's arrangement gives a year
    pred = {r["pin"]: r for r in T.csv.DictReader(open(C.HERE / "predictions.csv", encoding="utf-8"))}; hold = {r["pin"]: r for r in T.csv.DictReader(open(C.HERE / "withheld.csv", encoding="utf-8"))}
    und = [p for p in rows if rows[p]["kind"] == "none" and re.search(r"year 1\d\d\d|1289-1290", rows[p]["volume"])]
    out["undated_with_a_dated_volume"] = {p: dict(title=rows[p]["row"]["Title"].strip(), volume=rows[p]["volume"], **({k: pred[p][k] for k in ("estimate", "low", "high")} if p in pred else dict(withheld=hold[p]["reason"], later_score=hold[p]["later_score"]))) for p in und}

    # 6. words that rise and fall: share of tablets with the word, each month block counted as at most 8 tablets
    eras = ((1290, 1294), (1295, 1299), (1300, 1304), (1305, 1309)); era = lambda p: next(i for i, (a, b) in enumerate(eras) if a <= rows[p]["y"] <= b)
    def shares(pins):
        size = Counter(block(p) for p in pins); w = {p: min(1, T.CAP / size[block(p)]) for p in pins}; tot = [0.0] * 4; c = defaultdict(lambda: [0.0] * 4); seen = Counter()
        for p in pins:
            tot[era(p)] += w[p]
            for g in set(W.grams(texts[p], "12")): c[g][era(p)] += w[p]; seen[g] += 1
        return {g: [x / t for x, t in zip(v, tot)] for g, v in c.items() if seen[g] >= 25}, seen
    a, na = shares(dev); b, nb = shares(held); lines = []
    slope = lambda v: (v[2] + v[3] - v[0] - v[1]) / (sum(v) / 4 * (1 - sum(v) / 4)) ** .5
    for g in set(a) & set(b):
        x, y = slope(a[g]), slope(b[g])
        if x * y > 0: lines.append((min(abs(x), abs(y)) * (1 if x > 0 else -1), g))
    lines.sort(); pick = lines[:60] + lines[::-1][:60]
    C.write(C.HERE / "trends.csv", [dict(word=g, direction="rises" if v > 0 else "falls", **{f"dev_{e[0]}_{e[1]}": round(a[g][i], 3) for i, e in enumerate(eras)},
            **{f"held_{e[0]}_{e[1]}": round(b[g][i], 3) for i, e in enumerate(eras)}, tablets=na[g] + nb[g]) for v, g in pick])
    title = re.compile("سلطان ?الشهدا"); named = [p for p in rows if title.search(" ".join(W.WORD.findall(W.fold(rows[p]["raw"].decode("utf-8-sig")))))]
    out["king_of_martyrs"] = dict(plain_dates_by_year=dict(sorted(Counter(rows[p]["y"] for p in named if rows[p]["kind"] == "plain").items())),
                                  undated={p: [pred[p]["low"], pred[p]["high"]] if p in pred else hold[p]["reason"] for p in named if rows[p]["kind"] == "none"})
    out["trend_words_tested"] = dict(in_both=len(set(a) & set(b)), same_direction=len(lines))
    (C.HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k_, v in out.items(): print(k_, json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
