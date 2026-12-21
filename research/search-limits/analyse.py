"""Thresholds, calibration, power and hits from the output of scan.c. Run through run.py.

python3 -B analyse.py WORKDIR thresholds | calibration | power | room | hits
"""

from collections import defaultdict
import csv
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GROUPS = ["L", "W", "Pl", "Pw", "Kl", "Kw", "Gl", "Gw"]
NAMES = {"L": "Every k-th letter", "W": "Every k-th word", "Pl": "n-th letter of each paragraph",
         "Pw": "n-th word of each paragraph", "Kl": "Key-word steps, letters", "Kw": "Key-word steps, words",
         "Gl": "Growing steps, letters", "Gw": "Growing steps, words"}
CALIBRATION, HELD_OUT, PLANTS = range(1, 21), range(21, 31), range(31, 36)
SHARE = .01 / len(GROUPS)
TOP = 200


def best(path):
    """{group: {text: best open score}}"""
    out = {g: {} for g in GROUPS}
    for line in open(path):
        if line[0] != "#":
            g, text, open_, _ = line.split("\t")
            out[g][int(text)] = float(open_)
    return out


def load(work, name):
    return json.loads((HERE / name).read_text())


def save(name, data):
    (HERE / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def thresholds(work):
    copies = [best(work / f"null_{i}.tsv.best") for i in CALIBRATION]
    result = {}
    for g in GROUPS:
        scores = sorted((s for c in copies for s in c[g].values()), reverse=True)[:TOP]
        u = scores[-1]
        mean = sum(s - u for s in scores) / TOP
        rate = min(1, (1 - 1.96 / math.sqrt(TOP)) / mean)
        per_copy = TOP / len(copies)
        result[g] = dict(u=u, mean_excess=round(mean, 3), rate_used=round(rate, 3), highest_null=scores[0],
                         threshold=round(u + math.log(per_copy / SHARE) / rate, 2),
                         score_for_expected={str(e): round(u + math.log(per_copy / e) * mean, 2) for e in (5, 1, .2)})
        print(g, result[g])
    save("thresholds.json", result)


def bars(work):
    """The best open score of each text in the calibration copies and under the control rules."""
    out = {g: defaultdict(float) for g in GROUPS}
    for path in [work / f"null_{i}.tsv.best" for i in CALIBRATION] + [work / "control.tsv.best"]:
        for g, row in best(path).items():
            for text, s in row.items():
                out[g][text] = max(out[g][text], s)
    return out


def calibration(work):
    limits = load(work, "thresholds.json")
    held = [best(work / f"null_{i}.tsv.best") for i in HELD_OUT]
    control = best(work / "control.tsv.best")
    result = {}
    for g in GROUPS:
        t = limits[g]
        row = {}
        for e, s in t["score_for_expected"].items():
            row[f"expected {e} texts per copy, score {s}"] = dict(
                held_out_per_copy=sum(x >= s for c in held for x in c[g].values()) / len(held),
                control_rules=sum(x >= s for x in control[g].values()))
        row["over the threshold"] = dict(held_out_all_copies=sum(x >= t["threshold"] for c in held for x in c[g].values()),
                                         control_rules=sum(x >= t["threshold"] for x in control[g].values()))
        row["highest"] = dict(held_out=max(x for c in held for x in c[g].values()), control_rules=max(control[g].values()))
        result[g] = row
        print(g, json.dumps(row))
    save("calibration.json", result)


def rising(shares):
    """Pool neighbours until the shares never fall. shares: [(length, found, runs)]"""
    blocks = []
    for n, k, m in shares:
        blocks.append([k, m, [n]])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            k2, m2, ns = blocks.pop()
            blocks[-1][0] += k2
            blocks[-1][1] += m2
            blocks[-1][2] += ns
    return [(n, k / m) for k, m, ns in blocks for n in ns]


def limit(shares, goal=.95):
    curve = rising(shares)
    before = (0, 0.0)
    for n, p in curve:
        if p >= goal:
            return round(before[0] + (n - before[0]) * (goal - before[1]) / (p - before[1]))
        before = n, p
    return None


WHO = {(0, 0): "Báb, Arabic", (0, 1): "Báb, Persian", (1, 0): "Bahá’u’lláh, Arabic", (1, 1): "Bahá’u’lláh, Persian"}
CONDITION = ["exact", "one in ten wrong", "slips"]


def band(group, rule):
    if group in ("L", "W"):
        k = int(rule.split()[-1])
        cuts = (10, 50, 150, 400) if group == "L" else (10, 40, 120)
        low = 2
        for c in cuts:
            if k <= c:
                return f"k {low}–{c}"
            low = c + 1
    return rule


def power(work):
    need, bar = load(work, "thresholds.json"), bars(work)
    cells = defaultdict(lambda: [0, 0])
    for i in PLANTS:
        for line in open(work / f"plants_{i}.tsv"):
            g, rule, _, host, author, lang, n, cond, open_, _, _, _, _, _ = line.rstrip("\n").split("\t")
            hit = float(open_) >= need[g]["threshold"] and float(open_) > bar[g][int(host)]
            for who in ("all", WHO[int(author), int(lang)]):
                cells[g, "all", who, int(cond), int(n)][0] += hit
                cells[g, "all", who, int(cond), int(n)][1] += 1
            cells[g, band(g, rule), "all", int(cond), int(n)][0] += hit
            cells[g, band(g, rule), "all", int(cond), int(n)][1] += 1
    curves = defaultdict(list)
    with open(HERE / "power.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("group rules passage condition length found runs share".split())
        for (g, rules, who, cond, n), (k, m) in sorted(cells.items(), key=lambda x: (GROUPS.index(x[0][0]), x[0][1:])):
            w.writerow([g, rules, who, CONDITION[cond], n, k, m, round(k / m, 3)])
            curves[g, rules, who, cond].append((n, k, m))
    result = defaultdict(dict)
    for (g, rules, who, cond), shares in curves.items():
        name = " | ".join(x for x in (rules if rules != "all" else "", who if who != "all" else "", CONDITION[cond]) if x)
        result[g][name] = dict(found_95=limit(shares), found_50=limit(shares, .5), longest_tried=max(s[0] for s in shares),
                               share_at_longest=round(shares[-1][1] / shares[-1][2], 3))
    save("limits.json", result)
    for g in GROUPS:
        print(g, {k: (v["found_95"], v["found_50"]) for k, v in result[g].items() if k.count("|") < 2 and "key" not in k and "para" not in k and "verse" not in k and "steps" not in k})


def overlapping(rows):
    """One row for each place: drop a stretch that shares half its places with a better one of the same text and group."""
    kept = []
    for r in sorted(rows, key=lambda r: -r["score"]):
        if not any(k["group"] == r["group"] and k["text"] == r["text"]
                   and len(k["set"] & r["set"]) >= .5 * min(len(k["set"]), len(r["set"])) for k in kept):
            kept.append(r)
    return kept


def rows(path, least=0):
    out = []
    for line in open(path):
        _, g, rule, way, text, score, _, n, cls, places = line.rstrip("\n").split("\t")
        if float(score) >= least:
            at = [int(x) for x in places.split(",")]
            out.append(dict(group=g, rule=rule, direction=way, text=int(text), score=float(score), n=int(n),
                            cls=cls, places=at, set=set(at)))
    return out


def hits(work, name="real.tsv"):
    need, bar = load(work, "thresholds.json"), bars(work)
    ids = [line.split()[0] for line in open(work / "pins.txt")]
    all_rows = rows(work / name)
    over = [r for r in all_rows if r["score"] >= need[r["group"]]["threshold"]]
    summary = {}
    for g in GROUPS:
        mine = [r for r in over if r["group"] == g]
        summary[g] = {c: dict(stretches=len(x), places=len(overlapping(x)), texts=len({r["text"] for r in x}))
                      for c in ("refrain", "alphabet", "list", "open") for x in [[r for r in mine if r["cls"] == c]] if x}
        print(g, need[g]["threshold"], summary[g])
    found = [r for r in overlapping([r for r in over if r["cls"] == "open"]) if r["score"] > bar[r["group"]][r["text"]]]
    beaten = [r for r in overlapping([r for r in over if r["cls"] == "open"]) if r["score"] <= bar[r["group"]][r["text"]]]
    near = []
    for g in GROUPS:
        near += [r for r in overlapping([r for r in all_rows if r["group"] == g and r["cls"] == "open"])
                 if r["score"] < need[g]["threshold"]][:3]

    def plain(r):
        return dict(group=r["group"], rule=r["rule"], direction=r["direction"], text=ids[r["text"]], text_index=r["text"],
                    score=r["score"], units=r["n"], best_in_copies_of_this_text=bar[r["group"]][r["text"]], places=r["places"])
    save("hits.json", dict(over_threshold_by_class=summary, hits=[plain(r) for r in found],
                           over_threshold_but_not_above_own_copies=[plain(r) for r in beaten],
                           three_highest_below_threshold=[plain(r) for r in near]))
    print("hits", len(found), "stopped by the text's own bar", len(beaten))


def room(work):
    """How many texts are long enough to hold a passage of the detection limit, for some rules of each group."""
    from texts import Texts
    texts, limits, result = Texts(work), load(work, "limits.json"), {}
    count = range(len(texts.ids))
    size = {"l": [texts.letter_start[texts.text_start[t + 1]] - texts.letter_start[texts.text_start[t]] for t in count],
            "w": [texts.text_start[t + 1] - texts.text_start[t] for t in count],
            "p": [texts.text_para[t + 1] - texts.text_para[t] for t in count]}
    keys = {"bab": (2, 1, 2), "vahid": (6, 1, 8, 4), "ali": (70, 30, 10), "qayyum": (100, 10, 6, 40)}
    laws = {"steps 1,2,3": lambda i: i, "steps 1,3,5": lambda i: 2 * i - 1, "steps 9,18,27": lambda i: 9 * i, "steps 19,38,57": lambda i: 19 * i}
    for g in GROUPS:
        n = limits[g]["exact"]["found_95"] or limits[g]["exact"]["longest_tried"]
        unit = "w" if g in ("W", "Pw", "Kw", "Gw") else "l"
        if g in ("L", "W"):
            spans = {f"k {k}": (n - 1) * k + 1 for k in ((2, 10, 50, 100, 200, 400) if g == "L" else (2, 10, 19, 40, 80, 120))}
        elif g[0] == "K":
            spans = {f"key {k}": sum(v[i % len(v)] for i in range(n - 1)) + 1 for k, v in keys.items()}
        elif g[0] == "G":
            spans = {k: sum(f(i) for i in range(1, n)) + 1 for k, f in laws.items()}
        else:
            spans, unit = {"paragraphs": n}, "p"
        result[g] = dict(units=n, texts_with_room={k: [sum(size[unit][t] >= v and texts.author[t] == a for t in count) for a in (0, 1)]
                                                   for k, v in spans.items()})
        print(g, result[g])
    save("room.json", dict(note="Texts long enough to hold a passage of the length found 95% of the time: [Bab, Baha'u'llah]. For n-th units of paragraphs, texts with that many paragraphs; short ones are passed over, so this is an upper limit.", groups=result))


if __name__ == "__main__":
    work = Path(sys.argv[1])
    {"thresholds": thresholds, "calibration": calibration, "power": power, "hits": hits, "room": room}[sys.argv[2]](work)
