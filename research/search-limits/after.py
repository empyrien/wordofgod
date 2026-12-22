"""Tables made after the real streams were scored. Nothing here decides a hit.

python3 -B after.py WORKDIR

after.json: texts at looser scores in the real order and in copies; what the explained stretches are; whether
the units of a candidate fill the changing place of a repeated formula; power for paragraphs, verses and keys.
stretches.csv: every stretch of the real streams with a score of 14 or more, and where it begins (paragraph:word:letter).
"""

from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys

from analyse import GROUPS, HELD_OUT, HERE, best, limit, load, overlapping, rows
from texts import Texts

WORDS = ("W", "Pw", "Kw", "Gw")


def frame(texts, group, places):
    """How far a stretch of words fills one place of a repeated formula. Shares of its steps at which
    the word before is the same beside both places, the word after is, or either is; and at which either is, or
    the word read also stands up to six places from the last one, so that the rule walks through the formula."""
    if group not in WORDS:
        return None
    w = texts.words
    t = bisect_right(texts.text_start, places[0]) - 1
    lo, hi = texts.text_start[t], texts.text_start[t + 1]
    count = Counter()
    for a, b in zip(places, places[1:]):
        before = min(a, b) > lo and w[a - 1] == w[b - 1]
        after = max(a, b) + 1 < hi and w[a + 1] == w[b + 1]
        beside = any(w[e] == w[b] for e in range(max(lo, a - 6), min(hi, a + 7)) if e != b)
        for name, yes in (("before", before), ("after", after), ("either", before or after), ("either or beside", before or after or beside)):
            count[name] += yes
    return {name: round(count[name] / (len(places) - 1), 2) for name in ("before", "after", "either", "either or beside")}


def main():
    work = Path(sys.argv[1])
    texts, need = Texts(work), load(work, "thresholds.json")
    real, held = best(work / "real.tsv.best"), [best(work / f"null_{i}.tsv.best") for i in HELD_OUT]
    looser = {}
    for g in GROUPS:
        looser[g] = {e: dict(score=s, real_folds_1_to_4=sum(x >= s and texts.fold[t] > 0 for t, x in real[g].items()),
                             copies_folds_1_to_4=sum(x >= s and texts.fold[t] > 0 for c in held for t, x in c[g].items()) / len(held))
                     for e, s in need[g]["score_for_expected"].items()}
        print(g, looser[g])

    over = [r for r in rows(work / "real.tsv") if r["score"] >= need[r["group"]]["threshold"] and r["cls"] != "open"]
    explained = defaultdict(lambda: defaultdict(list))
    for r in overlapping(over):
        explained[r["group"] + " " + r["cls"]][texts.ids[r["text"]]].append(r["score"])
    explained = {k: {t: dict(places=len(s), highest=max(s)) for t, s in sorted(v.items(), key=lambda x: -max(x[1]))} for k, v in explained.items()}
    print({k: list(v.items()) for k, v in explained.items()})

    hits = json.loads((HERE / "hits.json").read_text())
    slots = [dict(kind=kind, group=r["group"], rule=r["rule"], direction=r["direction"], text=r["text"], score=r["score"],
                  same_neighbour=frame(texts, r["group"], r["places"]))
             for kind, key in (("hit", "hits"), ("below the threshold", "three_highest_below_threshold")) for r in hits[key]]
    high = [r for r in overlapping([r for r in rows(work / "real.tsv") if r["group"] == "W" and r["cls"] == "open"])
            if r["score"] >= need["W"]["score_for_expected"]["1"]]
    high = [dict(rule=r["rule"], direction=r["direction"], text=texts.ids[r["text"]], fold=texts.fold[r["text"]], score=r["score"], units=r["n"],
                 fills_a_formula=frame(texts, "W", r["places"])) for r in high]
    for r in high:
        print(r)
    chance = [frame(texts, "W", r["places"]) for r in rows(work / "control.tsv") if r["group"] == "W" and r["cls"] == "open"]
    chance = {name: [sum(c[name] >= .5 for c in chance), len(chance)] for name in ("either", "either or beside")}
    print("open W stretches of the control rules with a share of half or more:", chance)

    with open(HERE / "stretches.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("group rule direction text fold score units class first_place".split())
        for r in sorted(rows(work / "real.tsv"), key=lambda r: (GROUPS.index(r["group"]), -r["score"])):
            place = ":".join(str(x) for x in texts.where(r["group"], r["places"][0])[1:] if x is not None)
            w.writerow([r["group"], r["rule"], r["direction"], texts.ids[r["text"]], texts.fold[r["text"]], r["score"], r["n"], r["cls"], place])

    split = defaultdict(Counter)
    for r in csv.DictReader(open(HERE / "power.csv", encoding="utf-8")):
        if r["passage"] == "all" and r["rules"] != "all" and r["condition"] == "exact":
            kind = r["rules"].split()[0] if r["group"][0] == "P" else r["rules"]
            split[r["group"], kind][int(r["length"]), "found"] += int(r["found"])
            split[r["group"], kind][int(r["length"]), "runs"] += int(r["runs"])
    parts = {}
    for (g, kind), c in split.items():
        shares = [(n, c[n, "found"], c[n, "runs"]) for n in sorted({n for n, _ in c})]
        parts[f"{g} {kind}"] = dict(found_95=limit(shares), found_50=limit(shares, .5), share_at_longest=round(shares[-1][1] / shares[-1][2], 3))
        print(g, kind, parts[f"{g} {kind}"])
    (HERE / "after.json").write_text(json.dumps(dict(
        texts_at_looser_scores=looser, explained_stretches_over_the_threshold=explained, fills_a_formula=slots, word_skips_open_at_the_score_of_one_text_per_copy=high,
        control_rules_word_skips_filling_a_formula=chance,
        power_by_kind_of_rule=parts), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
