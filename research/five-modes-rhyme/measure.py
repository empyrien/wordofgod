"""Measure rhyme at paragraph ends in each section of the Book of Five Modes (BB00005).

Usage: python3 measure.py COLLECTION
COLLECTION is PI_browser/data/collection at the pinned commit (see ../partial-inventory/README.md).
Writes catalogue.csv, endings.csv and result.json beside this script.
"""

import csv
from collections import Counter
import json
import math
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory  # noqa: E402

DAY = re.compile(r"^\(\s*(\S+)\s*\)$")
HEADING = re.compile(r"^بسم (?:الله|اله) (\S+) \1$")
CUT_HEADING = 107
LAST_PARAGRAPH = 1566  # ¶1567 onward belongs to no complete day
SHUFFLES = 100_000
SEED = 20261216
MODES = ["verses", "prayers", "homilies", "fourth mode", "Persian"]


def fold(text):
    return inventory.normalize(text).replace("ة", "ه").replace("ى", "ي")


def load(collection):
    for pin, _, raw in inventory.records(collection, "BB0000"):
        if pin == "BB00005":
            return inventory.paragraphs(raw)
    raise SystemExit("BB00005 not found")


def segment(paragraphs):
    days, current = [], None
    for number, text in enumerate(paragraphs[:LAST_PARAGRAPH], 1):
        day = DAY.match(text)
        if day:
            current = {"day": day[1], "marker": number, "sections": [{"start": number + 1, "heading": None, "paras": []}]}
            days.append(current)
            continue
        if current is None:
            continue
        heading = HEADING.match(text)
        if number == CUT_HEADING:  # «بسم الله الإله الإل», a heading cut short in the typed text
            heading = ("", "الإل")
        if heading:
            section = current["sections"][-1]
            if section["paras"] or (section["heading"] is not None and section["start"] != number - 1):
                current["sections"].append({"start": number, "heading": heading[1], "paras": []})
            else:
                section["heading"], section["start"] = heading[1], number
            continue
        current["sections"][-1]["paras"].append((number, text))
    for day in days:
        if len(day["sections"]) != 5:
            raise SystemExit(f"day {day['day']} has {len(day['sections'])} sections")
    return days


def endings(paras):
    kept = []
    for number, text in paras:
        words = fold(text).split()
        if len(words) < 2 or sum(len(w) for w in words) < 15:
            continue
        kept.append((number, words[-1]))
    return kept


def agreement(ends, size):
    pairs = list(zip(ends, ends[1:]))
    if not pairs:
        return None
    return sum(a[-size:] == b[-size:] for a, b in pairs) / len(pairs)


def entropy(letters):
    counts = Counter(letters)
    total = sum(counts.values())
    return -sum(c / total * math.log2(c / total) for c in counts.values())


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: -values[i])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            result[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return result


def friedman(table):
    n, k = len(table), len(table[0])
    sums = [sum(ranks(row)[j] for row in table) for j in range(k)]
    return 12 / (n * k * (k + 1)) * sum(s * s for s in sums) - 3 * n * (k + 1)


def main():
    collection = Path(sys.argv[1])
    days = segment(load(collection))
    catalogue, ending_rows, table, table2 = [], [], [], []
    for d, day in enumerate(days, 1):
        row, row2 = [], []
        for s, section in enumerate(day["sections"], 1):
            paras = section["paras"]
            kept = endings(paras)
            ends = [w for _, w in kept]
            r, r2 = agreement(ends, 1), agreement(ends, 2)
            letters = [w[-1] for w in ends]
            top = Counter(letters).most_common(1)[0] if letters else ("", 0)
            words = sum(len(fold(t).split()) for _, t in paras)
            catalogue.append({
                "day": d, "name": day["day"], "section": s, "mode": MODES[s - 1],
                "heading": section["heading"] or "", "first": paras[0][0], "last": paras[-1][0],
                "paragraphs": len(paras), "kept": len(kept), "words": words,
                "words_per_paragraph": round(words / len(paras), 1),
                "opening": " ".join(fold(paras[0][1]).split()[:6]),
                "R": round(r, 4), "R2": round(r2, 4), "entropy": round(entropy(letters), 3),
                "top_letter": top[0], "top_share": round(top[1] / len(letters), 3),
            })
            for number, word in kept:
                ending_rows.append({"day": d, "section": s, "paragraph": number, "last_word": word})
            row.append(r)
            row2.append(r2)
        table.append(row)
        table2.append(row2)

    observed = [sum(ranks(row)[j] for row in table) / len(table) for j in range(5)]
    rng = random.Random(SEED)
    low1 = high5 = big = 0
    stat = friedman(table)
    for _ in range(SHUFFLES):
        shuffled = [rng.sample(row, 5) for row in table]
        rk = [ranks(row) for row in shuffled]
        m1 = sum(r[0] for r in rk) / len(rk)
        m5 = sum(r[4] for r in rk) / len(rk)
        low1 += m1 <= observed[0] + 1e-12
        high5 += m5 >= observed[4] - 1e-12
        big += friedman(shuffled) >= stat - 1e-12
    observed2 = [sum(ranks(row)[j] for row in table2) / len(table2) for j in range(5)]
    first_place = Counter(max(range(5), key=lambda j: row[j]) + 1 for row in table)
    last_place = Counter(min(range(5), key=lambda j: row[j]) + 1 for row in table)
    pooled = {}
    for s in range(1, 6):
        rows = [c for c in catalogue if c["section"] == s]
        pooled[MODES[s - 1]] = {
            "median_R": sorted(c["R"] for c in rows)[6 - 1: 6 + 1],
            "mean_R": round(sum(c["R"] for c in rows) / 12, 4),
            "mean_R2": round(sum(c["R2"] for c in rows) / 12, 4),
            "paragraphs": sum(c["paragraphs"] for c in rows),
            "words": sum(c["words"] for c in rows),
        }
    result = {
        "days": len(days), "sections": 5 * len(days),
        "mean_rank_by_R": dict(zip(MODES, (round(x, 3) for x in observed))),
        "mean_rank_by_R2": dict(zip(MODES, (round(x, 3) for x in observed2))),
        "test_1_verses_rhyme_most": {"mean_rank": round(observed[0], 3), "p_one_sided": (low1 + 1) / (SHUFFLES + 1), "alpha": 0.025},
        "test_2_persian_rhymes_least": {"mean_rank": round(observed[4], 3), "p_one_sided": (high5 + 1) / (SHUFFLES + 1), "alpha": 0.025},
        "friedman": {"statistic": round(stat, 3), "p_permutation": (big + 1) / (SHUFFLES + 1)},
        "days_where_section_is_highest": {str(k): v for k, v in sorted(first_place.items())},
        "days_where_section_is_lowest": {str(k): v for k, v in sorted(last_place.items())},
        "by_mode": pooled,
        "shuffles": SHUFFLES, "seed": SEED,
    }
    with (HERE / "catalogue.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(catalogue[0]))
        w.writeheader()
        w.writerows(catalogue)
    with (HERE / "endings.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ending_rows[0]))
        w.writeheader()
        w.writerows(ending_rows)
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
