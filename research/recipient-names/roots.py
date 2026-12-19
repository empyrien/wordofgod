"""Second addendum: a word with the root of the recipient's name in the opening paragraph. python3 roots.py COLLECTION"""
import csv, json, math, random, re, sys
from collections import Counter, defaultdict
import common as c
ROOTS = {n: re.compile(p) for n, p in json.loads((c.HERE / "roots.json").read_text(encoding="utf-8")).items()}
DEALS, rng = 9999, random.Random(20261213)
catalog = c.inventory.catalog(c.Path(sys.argv[1]))
D = c.load(sys.argv[1])
SKIP = {"عبد", "ابو", "ابا", "ابي", "اسم", "اسمي"}

def found(d, n):
    w = d["paras"][0][:16]
    return [x for i, x in enumerate(w) if x != n and not (i and w[i - 1] in SKIP) and ROOTS[n].search(x)]

out, rows, p = {}, [], {}
for author in ("BB", "BH"):
    people = defaultdict(list)
    for d in D:
        field = catalog[d["pin"]]["Recipient"].strip()
        if d["pin"].startswith(author) and "?" not in field and not (author == "BB" and ("Karbala'i" in field and "Javad" in field or "Dayyan" in field)):
            people[(field, d["female"])].append(d)
    people = [(k, tuple(n for n in v[0]["names"] if n in ROOTS), v) for k, v in sorted(people.items())]
    people = [x for x in people if x[1]]
    texts = [d for x in people for d in x[2]]
    names = sorted({n for x in people for n in x[1]})
    rate = {n: sum(bool(found(d, n)) for d in texts) / len(texts) for n in names}
    vote = [{n: -math.log(rate[n]) * k / len(ds) for n in names if (k := sum(bool(found(d, n)) for d in ds))} for _, _, ds in people]
    lab = [x[1] for x in people]
    total = lambda deal: sum(v.get(n, 0.0) for v, j in zip(vote, deal) for n in lab[j])
    groups = [[i for i, x in enumerate(people) if x[0][1] == f] for f in (False, True)]
    seen, null = total(range(len(people))), []
    for _ in range(DEALS):
        deal = list(range(len(people)))
        for g in groups:
            x = g[:]
            rng.shuffle(x)
            for i, j in zip(g, x):
                deal[i] = j
        null.append(total(deal))
    p[author] = (1 + sum(x >= seen - 1e-9 for x in null)) / (DEALS + 1)
    mean = sum(null) / DEALS
    hit = [(k, n, d, found(d, n)) for k, ns, ds in people for n in ns for d in ds if found(d, n)]
    out[author] = dict(recipients=len(people), texts=len(texts), texts_that_hit=len({d["pin"] for _, _, d, _ in hit}), recipients_that_hit=len({k for k, *_ in hit}),
                       score=round(seen, 2), chance_mean=round(mean, 2), chance_sd=round((sum((x - mean) ** 2 for x in null) / DEALS) ** .5, 2), p=p[author])
    rows += [(author, d["pin"], k[0], n, round(rate[n], 4), " ".join(f), " ".join(d["paras"][0][:16])) for k, n, d, f in hit]
a, b = sorted(p, key=p.get)
out[a]["adjusted_p"] = min(1, 2 * p[a])
out[b]["adjusted_p"] = min(1, max(2 * p[a], p[b]))
json.dump(out, open(c.HERE / "roots-result.json", "w"), indent=1)
with open(c.HERE / "roots-hits.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["author", "pin", "recipient", "name", "share_of_texts", "words", "opening"])
    w.writerows(rows)
print(json.dumps(out, indent=1))
