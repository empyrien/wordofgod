"""Added after the result: the initials of every line text, and how much of the verse was covered. Usage: after.py COLLECTION"""
from collections import Counter
import csv, json, sys
from names import HERE, table
sys.path.insert(0, str(HERE))
from run import material
from streams import show
texts = material(sys.argv[1])
rows = []
for t in texts:
    if t["lines"]:
        end = Counter(tuple(u[-1][-2:]) for u in t["units"]).most_common(1)[0]
        halves = [h for h in t["halves"] if len(h) == 2]
        rows.append(dict(text=t["pin"], units=len(t["units"]), typed_in_halves=len(halves), commonest_ending=show(end[0]),
                         share_with_it=round(end[1] / len(t["units"]), 2), first_letters=show(t["first"]),
                         second_half_letters=show(h[1][0][0] for h in halves)))
rows.sort(key=lambda r: r["text"])
with open(HERE / "line-texts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
    w.writeheader(); w.writerows(rows)
out = dict(texts=len(texts), bab=sum(t["pin"].startswith("BB") for t in texts), line_texts=len(rows),
           line_texts_bab=sum(r["text"].startswith("BB") for r in rows), names_by_length=dict(sorted(Counter(map(len, table())).items())))
(HERE / "after.json").write_text(json.dumps(out, indent=1) + "\n")
print(out)
for r in rows:
    print(r["text"], r["units"], r["typed_in_halves"], r["commonest_ending"], r["share_with_it"], r["first_letters"][:90], r["second_half_letters"][:60])
