"""Compare the two readers of part B. Usage: python3 score_b.py"""
import csv, json
from collections import Counter
from run import HERE

rows = {int(r["number"]): r for r in csv.DictReader(open(HERE / "places.csv", encoding="utf-8")) if r["number"]}
one, two = ({r["number"]: r for r in json.loads((HERE / f"reader-{k}.json").read_text())} for k in (1, 2))
assert set(one) == set(two) == set(rows)
table, out = Counter(), []
for n in sorted(rows):
    a, b = one[n], two[n]
    table[rows[n]["pin"][:2], a["use"], b["use"]] += 1
    out.append({"number": n, "pin": rows[n]["pin"], "paragraph": rows[n]["paragraph"], "use 1": a["use"], "use 2": b["use"],
                "year 1": a["year_named"], "year 2": b["year_named"], "quoted 1": a["quoted"], "quoted 2": b["quoted"]})
agree = sum(r["use 1"] == r["use 2"] for r in out)
p0 = agree / len(out)
m1, m2 = Counter(r["use 1"] for r in out), Counter(r["use 2"] for r in out)
pe = sum(m1[k] * m2[k] for k in m1) / len(out) ** 2
summary = {"places": len(out), "agree on use": agree, "kappa": round((p0 - pe) / (1 - pe), 2),
           "by author and codes": {f"{k[0]} {k[1]}/{k[2]}": v for k, v in sorted(table.items())},
           "year by either": [r for r in out if "year" in (r["use 1"], r["use 2"])]}
(HERE / "readings.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
with open(HERE / "readings.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(json.dumps(summary, ensure_ascii=False, indent=1))
