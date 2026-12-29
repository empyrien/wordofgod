"""Score the protocol's tests. Usage: python3 score.py"""
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAWS = 99999


def load():
    places = {r["id"]: r for r in csv.DictReader(open(HERE / "places.csv", encoding="utf-8"))}
    for reader in "ab":
        for s in "12":
            for r in csv.DictReader(open(HERE / f"codes-{s}{reader}.csv", encoding="utf-8")):
                places[r["id"]][reader] = r
    assert all("a" in p and "b" in p for p in places.values())
    return places


def kappa(pairs):
    n = len(pairs)
    same = sum(a == b for a, b in pairs) / n
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    chance = sum(left[c] * right[c] for c in left) / n ** 2
    return dict(n=n, agreement=round(same, 3), kappa=round((same - chance) / (1 - chance), 3) if chance < 1 else None)


def allowed(code):
    return code["stands"] in ("W", "I")


def lean(code):
    if allowed(code):
        return int(code["story"] == "N")
    # N, "the passage does not show it", says nothing against the key
    return -int(code["story"] == "Y" and code["stands"] != "N")


def flip(scores, rng):
    used = [s for s in scores if s]
    total = sum(used)
    hits = sum(sum(s if rng.random() < .5 else -s for s in used) >= total - 1e-9 for _ in range(DRAWS))
    return dict(places=len(scores), not_zero=len(used), key=sum(s > 0 for s in used), story=sum(s < 0 for s in used),
                total=total, p=(hits + 1) / (DRAWS + 1))


def compare(figures, rng):
    texts = defaultdict(list)
    for p in figures:
        texts[p["pin"], p["name"] == "joseph"].append((allowed(p["a"]) + allowed(p["b"])) / 2)
    units = [(j, sum(v), len(v)) for (_, j), v in sorted(texts.items())]

    def gap(flags):
        a = [(s, n) for f, (_, s, n) in zip(flags, units) if f]
        b = [(s, n) for f, (_, s, n) in zip(flags, units) if not f]
        return sum(s for s, _ in a) / sum(n for _, n in a) - sum(s for s, _ in b) / sum(n for _, n in b)
    flags = [j for j, _, _ in units]
    if sum(n for j, _, n in units if not j) < 10:
        return dict(decided=False, comparison=sum(n for j, _, n in units if not j))
    seen, hits = gap(flags), 0
    for _ in range(DRAWS):
        rng.shuffle(flags)
        hits += gap(flags) >= seen - 1e-9
    out = dict(decided=True, gap=round(seen, 3), p=(hits + 1) / (DRAWS + 1))
    for j, label in ((True, "joseph"), (False, "others")):
        out[label] = dict(allowed=sum(s for k, s, _ in units if k == j), figures=sum(n for k, _, n in units if k == j),
                          texts=sum(k == j for k, _, _ in units))
    return out


def holm(tests):
    live = sorted((t["p"], k) for k, t in tests.items() if "p" in t)
    worst = 0
    for i, (p, k) in enumerate(live):
        worst = max(worst, min(1, p * (len(live) - i)))
        tests[k]["adjusted"] = worst


def table(places, field):
    return {f"{a}{b}": n for (a, b), n in Counter(tuple(sorted((p["a"][field], p["b"][field]))) for p in places).most_common()}


def main():
    rng = random.Random(20261214)
    places = load()
    agree = {f: kappa([(p["a"][f], p["b"][f]) for p in places.values()]) for f in ("who", "story", "ground")}
    both = [p for p in places.values() if p["a"]["who"] == p["b"]["who"] == "F"]
    agree["stands"] = kappa([(p["a"]["stands"], p["b"]["stands"]) for p in both])
    figures = [p for p in both if p["author"] == "BH" and p["known"] == "0"]
    joseph = [p for p in figures if p["name"] == "joseph"]
    scores = [(lean(p["a"]) + lean(p["b"])) / 2 for p in joseph]
    tests = {"1": flip(scores, rng), "2": compare(figures, rng)}
    holm(tests)
    by_text = defaultdict(list)
    for p, s in zip(joseph, scores):
        by_text[p["pin"]].append(s)
    result = dict(agreement=agree, tests=tests,
                  one_vote_per_text=flip([sum(v) / len(v) for v in by_text.values()], rng), tables={})
    for author, name in sorted({(p["author"], p["name"]) for p in places.values()}):
        mine = [p for p in places.values() if (p["author"], p["name"]) == (author, name)]
        fig = [p for p in mine if p in both]
        result["tables"][f"{author} {name}"] = dict(places=len(mine), who=table(mine, "who"), stands=table(fig, "stands"),
                                                    story=table(fig, "story"), ground=table(fig, "ground"))
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
