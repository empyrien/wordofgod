"""Combine the readers' codes and run test 1. Usage: python3 score.py"""
import csv, json
from collections import Counter
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = ("source", "result", "reach", "purpose")


def fisher(a, b, c, d):
    n, row, col = a + b + c + d, a + b, a + c
    p = lambda x: comb(row, x) * comb(n - row, col - x) / comb(n, col)
    return sum(p(x) for x in range(max(0, row + col - n), min(row, col) + 1) if p(x) <= p(a) * (1 + 1e-9))


def kappa(pairs):
    n = len(pairs)
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    chance = sum(left[k] * right[k] for k in left) / n / n
    same = sum(a == b for a, b in pairs) / n
    return round(same, 3), round((same - chance) / (1 - chance), 3)


def main():
    places = {r["id"]: r for r in csv.DictReader((HERE / "places.csv").open(encoding="utf-8"))}
    read = [{}, {}]
    for half in "AB":
        for who in (1, 2):
            for line in (HERE / f"read-{half}{who}.jsonl").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    read[who - 1][row["id"]] = row
    assert all(set(r) == set(places) for r in read)
    pairs = [(read[0][i]["instruction"], read[1][i]["instruction"]) for i in places]
    both = [i for i in places if read[0][i]["instruction"] == read[1][i]["instruction"] == "yes"]
    either = [i for i in places if "yes" in (read[0][i]["instruction"], read[1][i]["instruction"])]
    out = {"places": len(places), "agreement_and_kappa": kappa(pairs),
           "yes_or_not": kappa([(a == "yes", b == "yes") for a, b in pairs]),
           "codes": {f"{a}/{b}": n for (a, b), n in Counter(pairs).most_common()}, "both_yes": len(both), "either_yes": len(either)}
    for author in ("BB", "BH"):
        mine = [i for i in both if places[i]["pin"].startswith(author)]
        out[author] = {"instructions": len(mine), "texts": len({places[i]["pin"] for i in mine}),
                       **{k: Counter(read[0][i].get(k) if read[0][i].get(k) == read[1][i].get(k) else "readers differ" for i in mine) for k in KEYS}}
    cell = {a: ({p["pin"] for p in places.values() if p["pin"].startswith(a)}, {places[i]["pin"] for i in both if places[i]["pin"].startswith(a)}) for a in ("BB", "BH")}
    (b, b1), (h, h1) = cell["BB"], cell["BH"]
    out["test_1"] = {"BB": [len(b1), len(b)], "BH": [len(h1), len(h)], "p": round(fisher(len(b1), len(b) - len(b1), len(h1), len(h) - len(h1)), 5)}
    out["qualifying_rules_both"] = [i for i in both if all(r[i].get("source") == "passage" and r[i].get("reach") == "general" for r in read)]
    out["qualifying_rules_either"] = [i for i in either if any(r[i].get("source") == "passage" and r[i].get("reach") == "general" for r in read)]
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (HERE / "instructions.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "text", "paragraph", "readers"] + [f"{k}_{n}" for k in ("source", "steps", "result", "reach", "purpose", "quote") for n in (1, 2)] + ["link"])
        for i in sorted(either, key=lambda i: (places[i]["pin"], int(places[i]["paragraph"]))):
            w.writerow([i, places[i]["pin"], places[i]["paragraph"], "both" if i in both else "one"] + [r[i].get(k, "") for k in ("source", "steps", "result", "reach", "purpose", "quote") for r in read] + [places[i]["link"]])
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
