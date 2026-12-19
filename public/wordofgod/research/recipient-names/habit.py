"""Descriptive figures added after the second addendum was scored. python3 habit.py COLLECTION"""
import csv, json, re, sys
from math import comb
import common as c
catalog = c.inventory.catalog(c.Path(sys.argv[1]))
D = [d for d in c.load(sys.argv[1]) if "?" not in catalog[d["pin"]]["Recipient"]]
BH = [d for d in D if d["pin"].startswith("BH") and len(d["paras"]) > 1 and len(d["paras"][0]) <= 16]

def fisher(a, b, cc, d):
    n, r, k = a + b + cc + d, a + b, a + cc
    return sum(comb(k, x) * comb(n - k, r - x) for x in range(a, min(r, k) + 1)) / comb(n, r)

# 1. one divine name at a time: does the recipient carry the name?
PAIRS = [("الهادي", "هادي هدايت مهدي"), ("الصادق", "صادق"), ("الناصر", "نصرالله نصير نصر"), ("الكريم", "كريم عبدالكريم"), ("العزيز", "عزيز عزيزالله عبدالعزيز"),
         ("الحي", "يحيي"), ("البصير", "بصير"), ("المحمود", "محمود"), ("الحميد", "حميد احمد محمد محمود عبدالحميد"), ("الاكبر", "اكبر"), ("الكبريا", "اكبر"), ("العلي", "علي"), ("الاعلي", "علي")]
rows = []
for word, names in PAIRS:
    names = set(names.split())
    has = [d for d in BH if word in d["paras"][0]]
    a = sum(bool(names & set(d["names"])) for d in has)
    base = sum(bool(names & set(d["names"])) for d in BH)
    rows.append((word, " ".join(sorted(names)), len(has), a, base, len(BH), round(a / max(1, len(has)), 3), round(base / len(BH), 4),
                 float(f"{fisher(a, len(has) - a, base - a, len(BH) - len(has) - base + a):.3g}")))
with open(c.HERE / "divine-names.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["divine_name", "recipient_names", "openings_with_it", "of_these_to_a_namesake", "texts_to_a_namesake", "texts", "share", "share_overall", "fisher_one_sided_not_corrected"])
    w.writerows(rows)
for r in rows: print(r)
# 2. inside one formula: "His glory is greatness and X"
formula = {}
for d in BH:
    m = re.search(r"شانه العظمه و (?:القدره و )?(\S+)", " ".join(d["paras"][0]))
    if m:
        formula.setdefault(m[1], []).append("اكبر" in d["names"])
t = {k: (sum(v), len(v)) for k, v in sorted(formula.items(), key=lambda x: -len(x[1]))}
a, n = t["الكبريا"]; A = sum(x for x, _ in t.values()); N = sum(y for _, y in t.values())
res = dict(formula="شانه العظمه و X", akbar_and_all_by_last_word=t, fisher_one_sided=fisher(a, n - a, A - a, N - n - A + a))
json.dump(res, open(c.HERE / "formula.json", "w"), ensure_ascii=False, indent=1)
print(res)
