"""Test whether the ending signature of the Five Modes carries over to the four sections of the Book of Names (BB00003).

Usage: python3 measure.py COLLECTION [--structure]
COLLECTION is PI_browser/data/collection at the pinned commit (see ../partial-inventory/README.md).
--structure prints the segmentation only, with no paragraph endings.
Without it, writes units.csv, sections.csv, endings.csv and result.json beside this script.
"""

import csv
from collections import Counter
import json
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory  # noqa: E402

UNIT = re.compile(r"^\[\s*واحد")
PREDICTED = {1: "ن", 2: "ك", 3: "ه"}
SHUFFLES = 100_000
SEED = 20261216
ALPHA = 0.05 / 3
MIN_MODAL, MIN_R = 3, 4


def fold(text):
    return inventory.normalize(text).replace("ة", "ه").replace("ى", "ي")


def load(collection):
    for pin, _, raw in inventory.records(collection, "BB00003"):
        if pin == "BB00003":
            return inventory.paragraphs(raw)
    raise SystemExit("BB00003 not found")


ORDINAL_WORDS = {"الاول": 1, "الثاني": 2, "الثالث": 3, "الرابع": 4, "الراربع": 4}
PAIRED = re.compile(r"(الاول|الثاني|الثالث|الرابع|الراربع)\s+(?:في|فى)\s+(الاول|الثاني|الثالث|الرابع|الراربع)")


def section_marker(text):
    """Return the section number a paragraph marks, or None (protocol and addendum, repairs 1 and 2)."""
    words = text.split()
    if not words or len(words) > 8:
        return None
    first = inventory.normalize(words[0])
    if len(words) <= 6 and first in ORDINAL_WORDS:
        return ORDINAL_WORDS[first]
    paired = PAIRED.search(fold(text))
    if paired and ORDINAL_WORDS[paired[1]] == ORDINAL_WORDS[paired[2]]:
        return ORDINAL_WORDS[paired[1]]
    return None


def is_heading(text):
    words = text.split()
    return bool(words) and len(words) <= 6 and inventory.normalize(words[0]) == "بسم"


def segment(paragraphs):
    units = []
    for number, text in enumerate(paragraphs, 1):
        if UNIT.match(text.strip()):
            units.append({"marker": number, "label": text.strip(), "sections": [], "before": [], "headed": False, "implicit_first": False})
            continue
        if not units:
            continue
        unit = units[-1]
        position = section_marker(text)
        if position is not None:
            if position == 2 and not unit["sections"] and unit["headed"] and unit["before"]:
                unit["sections"].append({"position": 1, "start": unit["before"][0][0], "marker": "(none; repair 3)", "paras": unit["before"]})
                unit["implicit_first"] = True
            unit["sections"].append({"position": position, "start": number, "marker": text.strip(), "paras": []})
            continue
        if is_heading(text):
            if not unit["sections"]:
                unit["headed"] = True
            continue
        if text.strip().startswith("["):
            continue
        if unit["sections"]:
            unit["sections"][-1]["paras"].append((number, text))
        elif unit["headed"]:
            unit["before"].append((number, text))
    for unit in units:
        unit["eligible"] = [s["position"] for s in unit["sections"]] == [1, 2, 3, 4]
    return units


def endings(paras):
    kept = []
    for number, text in paras:
        words = fold(text).split()
        if len(words) < 2 or sum(len(w) for w in words) < 15:
            continue
        kept.append((number, words[-1]))
    return kept


def modal(letters):
    if len(letters) < MIN_MODAL:
        return None
    counts = Counter(letters)
    top = max(counts.values())
    return sorted(k for k, v in counts.items() if v == top)


def agreement(letters):
    if len(letters) < MIN_R:
        return None
    pairs = list(zip(letters, letters[1:]))
    return sum(a == b for a, b in pairs) / len(pairs)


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


def score_m(table):
    """table: list of units, each a list of 4 modal-letter lists (index 0 = position 1)."""
    return sum(PREDICTED[p] in row[p - 1] for row in table for p in (1, 2, 3))


def score_s(table):
    shares = []
    for p in range(4):
        counts = Counter()
        for row in table:
            for letter in row[p]:
                counts[letter] += 1 / len(row[p])
        shares.append(max(counts.values()) / len(table))
    return sum(shares) / 4


def mean_rank_first(table):
    return sum(ranks(row)[0] for row in table) / len(table)


def main():
    collection = Path(sys.argv[1])
    units = segment(load(collection))
    if "--structure" in sys.argv:
        bad = [u for u in units if not u["eligible"]]
        print(f"{len(units)} units, {len(units) - len(bad)} with sections 1-4 in order")
        for u in bad:
            print("excluded", u["marker"], u["label"], [(s["position"], s["start"], len(s["paras"])) for s in u["sections"]])
        sizes = Counter(len(s["paras"]) for u in units for s in u["sections"])
        print("paragraphs per section", sorted(sizes.items())[:15], "...")
        return

    unit_rows, section_rows, ending_rows = [], [], []
    modal_table, r_table = [], []
    for u in units:
        unit_rows.append({"marker": u["marker"], "label": u["label"], "sections": " ".join(str(s["position"]) for s in u["sections"]), "implicit_first": u["implicit_first"], "eligible": u["eligible"]})
        if not u["eligible"]:
            continue
        mrow, rrow = [], []
        for s in u["sections"]:
            kept = endings(s["paras"])
            letters = [w[-1] for _, w in kept]
            m, r = modal(letters), agreement(letters)
            mrow.append(m)
            rrow.append(r)
            words = sum(len(fold(t).split()) for _, t in s["paras"])
            section_rows.append({
                "unit": u["marker"], "label": u["label"], "position": s["position"], "first": s["paras"][0][0] if s["paras"] else "",
                "last": s["paras"][-1][0] if s["paras"] else "", "paragraphs": len(s["paras"]), "kept": len(kept), "words": words,
                "opening": " ".join(fold(s["paras"][0][1]).split()[:6]) if s["paras"] else "",
                "modal": "/".join(m) if m else "", "R": "" if r is None else round(r, 4),
            })
            for number, word in kept:
                ending_rows.append({"unit": u["marker"], "position": s["position"], "paragraph": number, "last_word": word})
        if all(m is not None for m in mrow):
            modal_table.append(mrow)
        if all(r is not None for r in rrow):
            r_table.append(rrow)

    rng = random.Random(SEED)
    m_obs, s_obs, r_obs = score_m(modal_table), score_s(modal_table), mean_rank_first(r_table)
    m_ge = s_ge = r_le = 0
    for _ in range(SHUFFLES):
        mt = [rng.sample(row, 4) for row in modal_table]
        m_ge += score_m(mt) >= m_obs
        s_ge += score_s(mt) >= s_obs - 1e-12
        rt = [rng.sample(row, 4) for row in r_table]
        r_le += mean_rank_first(rt) <= r_obs + 1e-12

    def p(count):
        return (count + 1) / (SHUFFLES + 1)

    by_position = {}
    for pos in range(1, 5):
        rows = [r for r in section_rows if r["position"] == pos]
        letters = Counter()
        for r in rows:
            for x in (r["modal"].split("/") if r["modal"] else []):
                letters[x] += 1 / len(r["modal"].split("/"))
        rs = [r["R"] for r in rows if r["R"] != ""]
        by_position[pos] = {
            "sections": len(rows),
            "modal_letters": {k: round(v, 2) for k, v in letters.most_common(6)},
            "mean_R": round(sum(rs) / len(rs), 4) if rs else None,
            "words_per_paragraph": round(sum(r["words"] for r in rows) / max(1, sum(r["paragraphs"] for r in rows)), 1),
        }
    expected_m = sum(sum(PREDICTED[p] in row[q] for q in range(4)) / 4 for row in modal_table for p in (1, 2, 3))
    result = {
        "units": len(units), "eligible_units": sum(u["eligible"] for u in units),
        "units_in_modal_tests": len(modal_table), "units_in_rank_test": len(r_table),
        "test_1_signature_in_predicted_order": {"M": m_obs, "of": 3 * len(modal_table), "expected_under_null": round(expected_m, 2), "p_one_sided": p(m_ge), "alpha": round(ALPHA, 4), "hit": p(m_ge) <= ALPHA},
        "test_2_position_carries_signature": {"S": round(s_obs, 4), "p_one_sided": p(s_ge), "alpha": round(ALPHA, 4), "hit": p(s_ge) <= ALPHA},
        "test_3_first_section_rhymes_most": {"mean_rank": round(r_obs, 3), "p_one_sided": p(r_le), "alpha": round(ALPHA, 4), "hit": p(r_le) <= ALPHA},
        "by_position": by_position,
        "predicted": PREDICTED, "shuffles": SHUFFLES, "seed": SEED,
    }
    for name, rows in (("units.csv", unit_rows), ("sections.csv", section_rows), ("endings.csv", ending_rows)):
        with (HERE / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
