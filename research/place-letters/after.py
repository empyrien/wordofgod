"""Checks made after the planned tests had been scored. Nothing here is a planned result.

python3 after.py COLLECTION   writes after.json and beside.csv
"""
import collections, csv, json, random, sys
from pathlib import Path
import score, towns
from towns import HERE, LETTER, TOWNS, load, matches, plain, surname
score.DEALS = 19_999
rows = list(load(Path(sys.argv[1])))
bh = [r for r in rows if r[0].startswith("BH")]
out = {}
COUNTRIES = {"Egypt", "India", "Iran", "Iraq"}


def same_text(drop=(), skip=(), only=lambda l: True):
    t = sorted(((pin, len(w), sorted({l for _, l in c if l not in drop and only(l)}), plain(w) - set(skip)) for pin, _, w, c in bh), key=lambda r: (r[1], r[0]))
    strata = [5 * i // len(t) for i in range(len(t))]
    s, m, p = score.permute([tuple(frozenset([l]) for l in x[2]) for x in t], [frozenset(x[3]) for x in t], strata, random.Random(1))
    return {"hits": s, "expected": round(m, 2), "p": round(p, 5)}


def people(drop=()):
    d = collections.defaultdict(lambda: [set(), set()])
    for _, row, _, c in bh:
        t = surname(row["Recipient"])
        if t:
            d[row["Recipient"].strip()][0].update(l for _, l in c if l not in drop); d[row["Recipient"].strip()][1].update(t)
    n = sorted(d)
    s, m, p = score.permute([(frozenset(d[k][0]),) for k in n], [frozenset(d[k][1]) for k in n], [0] * len(n), random.Random(1))
    return {"hits": s, "expected": round(m, 2), "p": round(p, 5)}


out["without_countries"] = same_text(skip=COUNTRIES)
out["one_letter_only"] = same_text(only=lambda l: len(l) == 1)
out["two_or_more_letters"] = same_text(only=lambda l: len(l) > 1)
for l in "طصخكشقم":
    out[f"same_text_without_{l}"] = same_text(drop=(l,))
    out[f"surname_without_{l}"] = people(drop=(l,))
# Same count with a wrong rule: the last letter of the name in place of the first.
real = towns.matches
last = lambda l, t: TOWNS[t].replace(" ", "")[-1] == l[0]
score.matches = last
out["last_letter_rule_same_text"], out["last_letter_rule_surname"] = same_text(), people()
score.matches = real
# Letters used, by author, in texts
use = {a: collections.Counter(l for r in rows if r[0][:2] == a for l in {x[0] for _, x in r[3]}) for a in ("BB", "BH")}
out["texts_by_first_letter"] = {a: dict(sorted(c.items(), key=lambda x: (-x[1], x[0]))) for a, c in use.items()}
# A town written within four words of the letter that stands for it
beside = []
for pin, row, w, c in rows:
    for i, l in c:
        near = w[max(0, i - 4):i + 8]
        for t in plain(near):
            if matches(l, t):
                beside.append([pin, l, t, " ".join(w[max(0, i - 8):i + 12])])
with (HERE / "beside.csv").open("w", newline="", encoding="utf-8") as f:
    o = csv.writer(f, lineterminator="\n"); o.writerow("text letters town passage".split()); o.writerows(beside)
out["beside"] = len(beside)
# The catalogue's own place column: not independent
agree = total = 0
for pin, row, w, c in bh:
    t = towns.ENGLISH.get(row["Place"].strip())
    if t:
        total += 1; agree += any(matches(l, t) for _, l in c)
out["catalogue_place"] = {"texts": total, "fits": agree}
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
