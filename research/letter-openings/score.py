"""Score the fresh openings for multiples of 171 under the null models of the earlier count.

Usage: python3 score.py candidates.json J1.json J2.json ../changed-word-reading/second-text-letters.csv ../changed-word-reading/manuscript-check/results.csv openings.csv result.json
"""
import csv
import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import header_review as earlier


def test(parts, fixed):
    observed, mean, tail = earlier.exact_null(parts, fixed)
    return dict(strings=len(parts), multiples_of_171=observed, expected=round(float(mean), 4), p=round(float(tail), 5))


def at_least(k, n, rate):
    return float(sum(comb(n, i) * rate**i * (1 - rate)**(n - i) for i in range(k, n + 1)))


def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    judges = [json.load(open(p, encoding="utf-8"))["answers"] for p in sys.argv[2:4]]
    known = set()
    for row in csv.DictReader(open(sys.argv[4], encoding="utf-8")):
        known |= {earlier.letters(row["inba3_reads"]), earlier.letters(row["second_text_reads"])}
    for row in csv.DictReader(open(sys.argv[5], encoding="utf-8")):
        if row["check"] == "letters":
            known |= {earlier.letters(row[f"reader_{i}_read"]) for i in (1, 2)}
    rows = []
    for word in data["words"]:
        said = [j[word["id"]] for j in judges]
        if "letters" not in said and "unsure" not in said:
            continue
        value = earlier.score(word["form"])
        rows.append(dict(id=word["id"], letters=word["form"], judge_1=said[0], judge_2=said[1], both=said == ["letters"] * 2,
                         in_the_commentary=word["form"] in known, value=value, multiple_of_171=value % 171 == 0,
                         places=len(word["places"]), where=" ".join(f"{p['pin']}:{p['paragraph']}" for p in word["places"])))
    with open(sys.argv[6], "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    result = dict(texts=data["texts"], invocations=data["invocations"], distinct_words=len(data["words"]),
                  judges_differ=[r["id"] for r in rows if not r["both"]])
    for name, kept in (("both judges", [r for r in rows if r["both"]]), ("with disputed words", rows)):
        fresh = [r["letters"] for r in kept if not r["in_the_commentary"]]
        alm = [s[3:] for s in fresh if s.startswith(earlier.PREFIX) and len(s) > 3]
        part = dict(detached_strings=len(kept), also_in_the_commentary=sum(r["in_the_commentary"] for r in kept), fresh=len(fresh), fresh_alm_with_suffix=len(alm))
        if fresh:
            part["second_test_all_fresh"] = test(fresh, 0)
        if alm:
            main_test = test(alm, earlier.score(earlier.PREFIX))
            main_test["eligible_at_ten"] = len(alm) >= 10
            main_test["chance_of_a_result_at_.05_if_rate_is_3_in_25"] = next((round(at_least(k, len(alm), Fraction(3, 25)), 3) for k in range(len(alm) + 1) if tail(alm, k) <= .05), 0)
            part["main_test_alm_with_suffix"] = main_test
        result[name] = part
    Path(sys.argv[7]).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


def tail(parts, k):
    """Chance of k or more multiples under the null."""
    pool = [earlier.VALUES[c] for c in "".join(parts)]
    top = max(map(len, parts))
    ways = {(0, 0): 1}
    for v in pool:
        for (size, residue), count in list(ways.items()):
            if size < top:
                key = (size + 1, (residue + v) % 171)
                ways[key] = ways.get(key, 0) + count
    fixed = earlier.score(earlier.PREFIX)
    chance = [1.0]
    for part in parts:
        hit = ways.get((len(part), -fixed % 171), 0) / comb(len(pool), len(part))
        chance = [(chance[i] if i < len(chance) else 0) * (1 - hit) + (chance[i - 1] * hit if i else 0) for i in range(len(chance) + 1)]
    return sum(chance[k:])


if __name__ == "__main__":
    main()
