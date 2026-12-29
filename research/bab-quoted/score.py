"""Score the planned tests. Usage: python3 score.py --power | python3 score.py"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAWS = 99999
SEED = 20261214
PREDICT = {"+": "D", "-": "E"}


def rows(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def codes(name, key):
    return {r[key]: r for r in rows(name)}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return dict(n=n, agree=round(po, 3), kappa=round((po - pe) / (1 - pe), 3) if pe < 1 else None)


def combos(src, uses):
    """Scores for one place over the four pairs of readers: (rule only − plain only, rule right, rule right in the wider form)."""
    margin, right, wide, n = 0, 0, 0, 0
    for s, u in product(src, uses):
        rule = PREDICT.get(s["tone"])
        if rule is None:
            continue
        n += 1
        r, p = u["about"] == rule, u["about"] == s["about"]
        margin += r - p
        right += r
        wide += r or (rule == "D" and u["about"] == "V")
    return (margin / 4, right / 4, wide / 4, n)


def signflip(scores, rng, draws=DRAWS):
    x = [s for s in scores if s]
    if not x:
        return None
    total = sum(x)
    hits = sum(sum(v if rng.random() < .5 else -v for v in x) >= total - 1e-9 for _ in range(draws))
    return (hits + 1) / (draws + 1)


def holm(ps):
    order, out, run = sorted(ps, key=ps.get), {}, 0
    for i, k in enumerate(order):
        run = max(run, min(1, ps[k] * (len(ps) - i)))
        out[k] = run
    return out


def main():
    rng = random.Random(SEED)
    places = rows("places.csv")
    src = [codes(f"sources-{i}.csv", "source_id") for i in (1, 2)]
    bab = [p for p in places if p["kind"] == "bab"]
    if "--power" in sys.argv:
        differ = []
        for p in bab:
            s = [c[p["source_id"]] for c in src]
            differ.append(sum(PREDICT.get(x["tone"]) not in (None, x["about"]) for x in s) / 2)
        out = dict(places=len(bab), differ_for_both=sum(d == 1 for d in differ), differ_for_one=sum(d == .5 for d in differ), power={})
        for rate in (.5, .6, .7):
            for usable in (.5, .7):
                wins = 0
                for _ in range(400):
                    x = []
                    for d in differ:
                        if d and rng.random() < usable:
                            t = rng.random()
                            x.append(d if t < rate else -d if t < rate + .2 else 0)
                    p = signflip(x, rng, 499)
                    wins += p is not None and p <= .05 / 3 and sum(1 for v in x if v) >= 20
                out["power"][f"rule {rate}, usable {usable}"] = wins / 400
        print(json.dumps(out, indent=1))
        (HERE / "power.json").write_text(json.dumps(out, indent=1) + "\n")
        return
    use = [codes(f"uses-{i}.csv", "use_id") for i in (1, 2)]
    both = lambda p, f: [c[p["use_id"]][f] for c in use]
    agreement = dict(
        source_about=kappa(*[[c[p["source_id"]]["about"] for p in bab] for c in src]),
        source_tone=kappa(*[[c[p["source_id"]]["tone"] for p in bab] for c in src]),
        use_quoted=kappa(*[[c[p["use_id"]]["quoted"] for p in places] for c in use]),
        use_about=kappa(*[[c[p["use_id"]]["about"] for p in places] for c in use]),
        use_means=kappa(*[[c[p["use_id"]]["means"] for p in places] for c in use]))
    usable = lambda p: "N" not in both(p, "about")
    main_set = [p for p in bab if usable(p) and all(q in "AU" for q in both(p, "quoted"))]

    def trial(sample, label, weights=None):
        res = [(p, combos([c[p["source_id"]] for c in src], [c[p["use_id"]] for c in use])) for p in sample]
        res = [(p, r) for p, r in res if r[3]]
        margins = [r[0] for _, r in res]
        right = sum(r[1] for _, r in res)
        n = len(res)
        srcs = [[c[p["source_id"]] for c in src] for p, _ in res]
        uses = [[c[p["use_id"]] for c in use] for p, _ in res]
        hits = 0
        table = {}
        for i, s in enumerate(srcs):
            for j, u in enumerate(uses):
                table[i, j] = combos(s, u)[1]
        idx = list(range(n))
        for _ in range(DRAWS if n else 0):
            rng.shuffle(idx)
            hits += sum(table[i, j] for i, j in enumerate(idx)) >= right - 1e-9
        chance = sum(table.values()) / n if n else None
        return dict(label=label, places=n, decided=sum(1 for m in margins if m), rule_better=sum(m > 0 for m in margins),
                    plain_better=sum(m < 0 for m in margins), margin=round(sum(margins), 2), p_better=signflip(margins, rng),
                    rule_right=round(right, 2), rule_right_by_chance=round(chance, 2) if n else None,
                    p_specific=(hits + 1) / (DRAWS + 1) if n else None, wider_rule_right=round(sum(r[2] for _, r in res), 2))

    first = trial(main_set, "all usable places")
    quran = [p for p in places if p["kind"] == "quran" and usable(p) and "W" not in both(p, "quoted")]
    score = {p["use_id"]: sum(a in "DE" for a in both(p, "about")) / 2 for p in main_set + quran}
    by = defaultdict(list)
    for p in main_set + quran:
        by[p["pin"]].append(p)
    strata = [v for v in by.values() if len({p["kind"] for p in v}) == 2]

    def diff(labels):
        total = 0
        for v, lab in zip(strata, labels):
            a = [score[p["use_id"]] for p, l in zip(v, lab) if l == "bab"]
            b = [score[p["use_id"]] for p, l in zip(v, lab) if l == "quran"]
            total += (sum(a) / len(a) - sum(b) / len(b)) * len(a) * len(b) / (len(a) + len(b))
        return total

    labels = [[p["kind"] for p in v] for v in strata]
    seen = diff(labels)
    hits = 0
    for _ in range(DRAWS):
        for lab in labels:
            rng.shuffle(lab)
        hits += abs(diff(labels)) >= abs(seen) - 1e-9
    third = dict(bab=len(main_set), quran=len(quran), share_bab=round(sum(score[p["use_id"]] for p in main_set) / max(1, len(main_set)), 3),
                 share_quran=round(sum(score[p["use_id"]] for p in quran) / max(1, len(quran)), 3), texts_with_both=len(strata),
                 difference=round(seen, 2), p=(hits + 1) / (DRAWS + 1))
    ps = dict(better=first["p_better"] or 1, specific=first["p_specific"], quran=third["p"])
    one = {}
    for p in main_set:
        one.setdefault(p["pin"], p)
    out = dict(agreement=agreement, quoted={k: Counter("/".join(sorted(both(p, "quoted"))) for p in places if p["kind"] == k) for k in ("bab", "quran")},
               test_1_and_2=first, test_3=third, adjusted={k: round(v, 5) for k, v in holm(ps).items()},
               decided_enough=first["decided"] >= 20,
               without_badi=trial([p for p in main_set if p["pin"] != "BH00004"], "without BH00004"),
               one_per_text=trial(list(one.values()), "first listed place of each text"),
               uses_bab=[Counter(c[p["use_id"]]["about"] for p in main_set) for c in use],
               uses_quran=[Counter(c[p["use_id"]]["about"] for p in quran) for c in use],
               means_bab=[Counter(c[p["use_id"]]["means"] for p in bab) for c in use],
               source_about=[Counter(c[p["source_id"]]["about"] for p in bab) for c in src],
               source_tone=[Counter(c[p["source_id"]]["tone"] for p in bab) for c in src])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (HERE / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
