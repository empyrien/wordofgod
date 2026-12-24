"""The held-out test: python3 test.py COLLECTION dev|test. Writes dev.json, or test.json and test.csv.

dev scores the development tablets against each other, always with the full hold-out. test fits on development
and scores the held-out half.
"""
import json, math, random, re, sys
from array import array
from collections import Counter, defaultdict
from statistics import median

sys.dont_write_bytecode = True
import common as C, dating as T, model as M, words as W  # noqa: E402
SEED = 20261221


def main(folder, half):
    rows, sp = C.tablets(folder), T.split(); texts = T.Texts(rows)
    dev = [p for p in sp if sp[p]["half"] == "dev"]; held = [p for p in sp if sp[p]["half"] == half]
    when, block = (lambda p: rows[p]["t"]), (lambda p: sp[p]["block"])
    truth = {p: when(p) for p in held}

    def measure(pred, pins=held):
        e = {p: abs(pred[p] - truth[p]) for p in pins}; v = list(e.values()); b = defaultdict(list)
        for p in pins: b[block(p)].append(e[p])
        return dict(tablets=len(v), median=round(median(v), 2), mean=round(sum(v) / len(v), 2),
                    **{f"within_{y}": round(sum(x <= y for x in v) / len(v), 3) for y in (1, 2, 3)},
                    mean_by_block=round(sum(sum(x) / len(x) for x in b.values()) / len(b), 2))

    def cover(d, pins):
        b = defaultdict(list)
        for p in pins: b[block(p)].append(d[p]["low"] <= truth[p] <= d[p]["high"])
        n = sum(map(len, b.values()))
        return dict(tablets=n, coverage=round(sum(sum(x) for x in b.values()) / n, 3), by_block=round(sum(sum(x) / len(x) for x in b.values()) / len(b), 3),
                    median_width=round(median(d[p]["high"] - d[p]["low"] for p in pins), 2)) if n else dict(tablets=0)

    fit = T.Dater(rows, texts, dev, when, block).calibrate(); d = fit.date(held)
    leave = {p: fit.leave(p, block(p)) for p in held}
    score = {p: d[p]["score"] for p in held}
    out = dict(half=half, tablets=len(held), wording=measure(score), estimate=measure({p: d[p]["estimate"] for p in held}))

    # baselines, with the same tablets left out
    base = {}
    def others(p): return [j for j in range(fit.n) if j not in leave[p]]
    left = {p: others(p) for p in held}; const = {p: median(fit.y[j] for j in left[p]) for p in held}
    base["constant"] = const; have = {}
    for key in ("Recipient", "Place"):
        v = [rows[q]["row"][key].strip() for q in dev]; base[key.lower()] = {}; have[key.lower()] = 0
        for p in held:
            w = rows[p]["row"][key].strip(); t = [fit.y[j] for j in left[p] if w and v[j] == w]; have[key.lower()] += bool(t)
            base[key.lower()][p] = median(t) if t else const[p]
    lang = [rows[q]["row"]["Language"] for q in dev]; base["length and language"] = {}
    for p in held:
        l = math.log(len(texts[p]) + 1)
        near = sorted((abs(fit.len[j] - l), fit.y[j]) for j in left[p] if lang[j] == rows[p]["row"]["Language"])[:100]
        base["length and language"][p] = median(t for _, t in near) if near else const[p]
    def meta(p):
        r = rows[p]["row"]; b = Counter({f"{k}:{r[k].strip() or 'none'}": 1 for k in ("Recipient", "Place", "Language")})
        b["length:%d" % round(2 * math.log(len(texts[p]) + 1))] = 1
        return b
    T.LEAST, keep = 2, T.LEAST
    s = T.Fit(rows, texts, dev, when, block, bag=meta, ridge=.3).score(held); T.LEAST = keep
    base["all four together"] = {p: s[p][0] for p in held}
    out["baselines"] = {k: dict(measure(v), **({"known_for": have[k]} if k in have else {})) for k, v in base.items()}
    best = min(base, key=lambda k: out["baselines"][k]["median"]); out["best_baseline"] = best

    # reference: neighbours in the manuscript volume (uses every dated tablet outside the block)
    natural = lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]
    order = defaultdict(list)
    for p in sp:
        for s_ in C.sigla(rows[p]["row"]["Manuscripts"]):
            v = C.volumes(s_)
            if v: order[v.pop()].append((natural(s_), p))
    near = defaultdict(list)
    for v, l in order.items():
        l.sort(key=lambda x: [str(y).zfill(8) for y in x[0]])
        for i, (_, p) in enumerate(l):
            for step in (-1, 1):
                j, got = i + step, 0
                while 0 <= j < len(l) and got < 2:
                    if block(l[j][1]) != block(p): near[p].append(when(l[j][1])); got += 1
                    j += step
    in_volume = [p for p in held if near[p]]
    out["reference_manuscript_neighbours"] = dict(measure({p: median(near[p]) for p in in_volume}, in_volume), wording_on_the_same=measure(score, in_volume)["median"])

    # the difference, by blocks
    err = lambda pred, p: abs(pred[p] - truth[p]); per = defaultdict(lambda: [0, 0.0])
    for p in held: per[block(p)][0] += 1; per[block(p)][1] += err(base[best], p) - err(score, p)
    bs = list(per.values()); rng = random.Random(SEED); diffs = []
    for _ in range(9999):
        pick = rng.choices(bs, k=len(bs)); diffs.append(sum(b for _, b in pick) / sum(a for a, _ in pick))
    diffs.sort(); out["gain_in_mean_error"] = dict(mean=round(sum(b for _, b in bs) / sum(a for a, _ in bs), 2), low=round(diffs[249], 2), high=round(diffs[9749], 2))

    # chance: dates dealt out again among the development blocks
    group = defaultdict(list)
    for i, b in enumerate(fit.block): group[b].append(i)
    names = list(group); mid = {b: median(fit.y[i] for i in group[b]) for b in names}
    if half == "test":
        m = 999; ys, means = array("d"), []
        for _ in range(m):
            deal = names[:]; rng.shuffle(deal); y = array("d", bytes(8 * fit.n))
            for a, b in zip(names, deal):
                for i in group[a]: y[i] = fit.y[i] - mid[a] + mid[b]
            mu = sum(y) / fit.n; means.append(mu); ys.extend(v - mu for v in y)
        al = array("d", bytes(8 * m * fit.n)); M.LIB.refit(fit.n, M.ptr(fit.ridge.inv, M.D), m, M.ptr(ys, M.D), M.ptr(al, M.D))
        k = M.gram(fit.vocabulary.rows([fit.bag(p) for p in held]), fit.x, len(fit.vocabulary.index)); errs = [[] for _ in range(m)]
        o = array("d", bytes(8 * m))
        for j, p in enumerate(held):
            s_ = array("i", sorted(leave[p])) or array("i", [0]); row = k[j * fit.n:(j + 1) * fit.n]
            M.LIB.without(fit.n, M.ptr(fit.ridge.inv, M.D), m, M.ptr(al, M.D), len(leave[p]), M.ptr(s_, M.N), 1, M.ptr(row, M.D), M.ptr(o, M.D), None)
            for c in range(m): errs[c].append(abs(means[c] + o[c] - truth[p]))
        meds = sorted(median(e) for e in errs)
        out["chance"] = dict(deals=m, median_of_medians=round(median(meds), 2), lowest=round(meds[0], 2), p=(1 + sum(x <= median(err(score, p) for p in held) for x in meds)) / (m + 1))

    # before 1291?
    early = T.early_group(rows, sp); train = [p for p in early if early[p][1] == "dev"]
    g = T.gate(rows, texts, train, [p for p in dev if rows[p]["y"] >= 1291], sp)
    e_held = [p for p in early if early[p][1] == half]; gs = {p: v[0] for p, v in g.score(e_held + held).items()}
    share = lambda pins: dict(tablets=len(pins), above=round(sum(gs[p] > T.GATE for p in pins) / len(pins), 3), below=round(sum(gs[p] < -T.GATE for p in pins) / len(pins), 3))
    out["before_1291"] = dict(trained_on=[len(train), g.n - len(train)], earlier=share(e_held), **{n: share([p for p in e_held if early[p][0] == n]) for n in sorted({early[p][0] for p in e_held})},
                              later=share([p for p in held if rows[p]["y"] >= 1291]), dated_1290=share([p for p in held if rows[p]["y"] == 1290]))

    # intervals
    ends = sorted((v, 1) for v in fit.y); why = {p: T.verdict(d[p], gs[p], fit.familiar) for p in held}; ok = [p for p in held if not why[p]]
    out["interval"] = dict(all=cover(d, held), publishable=dict(cover(d, ok), **{k: v for k, v in measure({p: d[p]["estimate"] for p in ok}, ok).items() if k != "tablets"}),
                           narrower=cover(d, [p for p in ok if d[p]["high"] - d[p]["low"] <= T.NARROW]), withheld=Counter(why[p] for p in held if why[p]),
                           by_year={y: cover(d, [p for p in held if rows[p]["y"] == y]) for y in range(C.FIRST, C.LAST + 1)},
                           by_length={f"{a}-{b - 1}": cover(d, [p for p in held if a <= d[p]["words"] < b]) for a, b in ((0, 70), (70, 100), (100, 200), (200, 500), (500, 10**6))},
                           constant=cover({p: dict(low=T.quantile(ends, .1), high=T.quantile(ends, .9)) for p in held}, held))
    if half == "test":
        # naive: single tablets dealt at random, nothing else held out
        pins = sorted(sp); rng2 = random.Random(SEED); rng2.shuffle(pins); a, b = pins[:len(pins) // 2], pins[len(pins) // 2:]
        for p in b: truth.setdefault(p, when(p))
        nv = T.Fit(rows, texts, a, when, block, hold=False).score(b); out["naive"] = measure({p: nv[p][0] for p in b}, b)
        v = T.Fit(rows, texts, dev, when, block, volumes=()).score(held); out["blocks_only"] = measure({p: v[p][0] for p in held})
        # what the signal is
        def again(name, prepare=W.words, train=dev, pins=held, bag=None):
            f = T.Fit(rows, T.Texts(rows, prepare), train, when, block, bag=bag); v = f.score(pins)
            out.setdefault("checks", {})[name] = dict(measure({p: v[p][0] for p in pins}, pins), trained_on=len(train), wording_on_the_same=measure(score, pins)["median"], constant=measure(const, pins)["median"])
        again("spelling as typed", W.raw_words)
        again("without the first 12 words", lambda t: W.words(t)[12:])
        common = {w for w, _ in Counter(w for p in dev for w in texts[p]).most_common(300)}
        again("300 commonest words only", bag=lambda p: Counter(w for w in texts[p] if w in common))
        bl = lambda p: any(v.startswith("BLIB") for v in rows[p]["codices"])
        again("British Library to others", train=[p for p in dev if bl(p)], pins=[p for p in held if not bl(p)])
        again("others to British Library", train=[p for p in dev if not bl(p)], pins=[p for p in held if bl(p)])
        # success
        out["success"] = dict(S1=out["baselines"][best]["median"] - out["wording"]["median"] >= 1 and out["gain_in_mean_error"]["low"] > 0,
                              S2=.7 <= out["interval"]["all"]["coverage"] <= .9 and out["interval"]["publishable"]["coverage"] >= .7,
                              S3=out["before_1291"]["earlier"]["above"] <= .1)
        r3 = lambda x: round(x, 2)
        C.write(C.HERE / "test.csv", [dict(pin=p, date=sp[p]["date"], block=block(p), year=r3(truth[p]), words=d[p]["words"], score=r3(d[p]["score"]), estimate=r3(d[p]["estimate"]),
                low=r3(d[p]["low"]), high=r3(d[p]["high"]), inside=int(d[p]["low"] <= truth[p] <= d[p]["high"]), later_score=r3(gs[p]), withheld=why[p], left_out=d[p]["left_out"],
                baseline=r3(base[best][p]), link=C.I.link(p)) for p in held])
    (C.HERE / f"{half}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
