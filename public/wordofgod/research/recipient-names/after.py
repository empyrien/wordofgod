"""Added after the results were known: the equal-value matches word by word, and the sensitivity of tests 6 and 7."""
import csv, json, math, random, sys
from collections import Counter
import common as c
D = c.load(sys.argv[1])
byp = {d["pin"]: d for d in D}
hits = [r for r in csv.DictReader(open(c.HERE / "tests-hits.csv", encoding="utf-8")) if r["test"] in "67"]
rows = []
for h in hits:
    d, n = byp[h["pin"]], h["name_found"]
    same = sorted({w for w in d["paras"][0] for x in (w, w[2:] if w.startswith("ال") else w)
                   if len(x) >= 3 and c.abjad(x) == c.abjad(n) and x != n and x != "ال" + n and n != "ال" + x})
    rows.append((h["test"], h["pin"], h["recipient_names"], n, c.abjad(n), " ".join(same), " ".join(d["paras"][0])))
with open(c.HERE / "equal-values.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["test", "pin", "recipient_names", "name", "value", "equal_words", "opening_paragraph"])
    w.writerows(rows)
res = json.load(open(c.HERE / "tests.json"))["results"]
out = {}
for t, a in (("6", "BH"), ("7", "BB")):
    e = [d for d in D if d["pin"].startswith(a) and len(d["paras"][0]) <= 16]
    r = res[t]
    cut = r["chance_mean"] + 2.5 * r["chance_sd"]      # normal approximation to .05/8
    weight = sum(math.log(len(D)) if a == "BB" else 3.9 for _ in e) / len(e)
    need = math.ceil((cut + .84 * r["chance_sd"] - r["chance_mean"]) / weight)
    out[t] = dict(author=a, texts=sum(d["pin"].startswith(a) for d in D), with_short_opening=len(e), about_needed=need, share=round(need / len(e), 3))
json.dump(out, open(c.HERE / "after.json", "w"), indent=1)
print(out)
for r in rows:
    if r[0] == "7": print(r)
print(Counter((r[3], r[5]) for r in rows if r[0] == "6").most_common(12))
