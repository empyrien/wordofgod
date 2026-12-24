"""Score the candidates of the protocol. Usage: python3 likeness.py COLLECTION"""
import csv, json, math, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from find import norm, pairs, inventory, STARTS, NAMES, MISSING

ARABIC = ["verses", "prayer", "homily", "commentary"]
CANDIDATES = ["BB00654", "BB00243", "BB00264"]
SIZE, LEAST = 1600, 700
PERSIAN = re.compile(r"(?<!\S)(?:است|كه|را|بوده|ميشود|اين|شده|از)(?!\S)")


def body(paras):
    keep = [p for i, p in enumerate(paras) if i and not pairs([p]) and not re.search(r"وانما البها", p)]
    return " ".join(keep).split()[:SIZE]


def grams(words):
    c = Counter()
    for w in words:
        w = f" {w} "
        for i in range(max(1, len(w) - 3)):
            c[w[i:i + 4]] += 1
    return c


def main():
    known, texts, late = {}, {}, set()
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BB"):
        paras = [norm(p) for p in inventory.paragraphs(raw)]
        if pin == "BB00005":
            days = list(range(1, 8)) + [9, 11, 12, 14, 17]
            for k, (a, b) in enumerate(zip(STARTS, STARTS[1:])):
                if k % 5 < 4:
                    known[(ARABIC[k % 5], days[k // 5])] = body(paras[a - 1:b - 1])
            continue
        words = body(paras)
        if sum(len(p.split()) for p in paras) < LEAST or len(words) < 400:
            continue
        if len(PERSIAN.findall(" ".join(words))) / len(words) > .02:
            continue
        texts[pin] = words
        if pairs(paras[:3]):
            late.add(pin)
    vec = {k: grams(w) for k, w in {**known, **texts}.items() if len(w) >= 100}
    df = Counter(g for v in vec.values() for g in v)
    n = len(vec)
    for k, v in vec.items():
        x = {g: (1 + math.log(c)) * math.log(n / df[g]) for g, c in v.items() if df[g] > 1}
        size = math.sqrt(sum(y * y for y in x.values())) or 1
        vec[k] = {g: y / size for g, y in x.items()}
    dot = lambda a, b: sum(y * b[g] for g, y in a.items() if g in b)
    def score(k, mode):
        others = [x for x in known if x[0] == mode and x != k and x in vec]
        return sum(dot(vec[k], vec[o]) for o in others) / len(others)
    allscores = {k: {m: score(k, m) for m in ARABIC} for k in vec}
    others = [t for t in texts if t not in CANDIDATES]
    out = {"texts": len(texts), "late style": len(late)}
    check = {}
    for m in ARABIC:
        ctl = sorted(allscores[t][m] for t in others)
        cut = ctl[int(.95 * len(ctl))]
        check[m] = {str(d): sum(allscores[(m, d)][m] > x for x in ctl) / len(ctl) for (mm, d) in known if mm == m and (mm, d) in vec}
        check[m] = {d: round(v, 3) for d, v in check[m].items()}
        out[f"known {m} above 95% of other texts"] = f"{sum(v > .95 for v in check[m].values())}/{len(check[m])}"
    out["share of other texts below each known piece"] = check
    best = {k: max(v.items(), key=lambda x: x[1]) for k, v in allscores.items()}
    result = {}
    for name, ctl in (("all", others), ("late style", [t for t in others if t in late])):
        ps = {c: (1 + sum(best[t][1] >= best[c][1] for t in ctl)) / (1 + len(ctl)) for c in CANDIDATES if c in best}
        run = 0
        for i, (c, p) in enumerate(sorted(ps.items(), key=lambda x: x[1])):
            run = max(run, min(1, p * (len(ps) - i)))
            result.setdefault(c, {"best mode": best[c][0], "score": round(best[c][1], 4)})[name] = {
                "controls": len(ctl), "p": round(p, 4), "adjusted p": round(run, 4)}
    out["candidates"] = result
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (HERE / "scores.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["text", "late style", *ARABIC, "best mode"])
        for k, v in sorted(allscores.items(), key=lambda x: -best[x[0]][1]):
            w.writerow([k if isinstance(k, str) else f"day {k[1]} {k[0]}", "yes" if k in late else "", *(round(v[m], 4) for m in ARABIC), best[k][0]])
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
