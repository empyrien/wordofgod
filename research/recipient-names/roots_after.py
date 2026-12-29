"""Added after roots.py was read: the same score on invocations only, in four versions. The last leaves out Amin, whose pattern wrongly matches another root. python3 roots_after.py COLLECTION"""
import csv, json, math, random, re, sys
from collections import defaultdict
import common as c
ROOTS = {n: re.compile(p) for n, p in json.loads((c.HERE / "roots.json").read_text(encoding="utf-8")).items()}
catalog = c.inventory.catalog(c.Path(sys.argv[1]))
D = c.load(sys.argv[1])
SKIP = {"عبد", "ابو", "ابا", "ابي", "اسم", "اسمي"}
START = re.compile(r"^(الله|بسم|باسم|هو|سبحان|الاقدس|الاعظم)")
NAMED = re.compile(r"^(?:و|ف|ب|ل|ك)*(?:ال|لل)?")
bare = lambda n: re.sub(r"^عبدال|^ابوال", "", n)

def found(d, n, strict):
    w = d["paras"][0]
    return [x for i, x in enumerate(w) if x != n and not (i and w[i - 1] in SKIP) and ROOTS[n].search(x)
            and not (strict and NAMED.sub("", x) == bare(n))]

def named(d, n):
    """The name itself, with or without an article or preposition, after the opening paragraph."""
    body = [w for p in d["paras"][1:] for w in p]
    return any(NAMED.sub("", w) == bare(n) for w in body) or n in "".join(body)

out, rows = {}, []
for author in ("BB", "BH"):
    for version, strict, drop in (("invocations", False, ()), ("not the name with its article", True, ()), ("without the name Ali", False, ("علي", "عبدالعلي")), ("without Ali and Amin", False, ("علي", "عبدالعلي", "امين"))):
        people = defaultdict(list)
        for d in D:
            field = catalog[d["pin"]]["Recipient"].strip()
            if (d["pin"].startswith(author) and "?" not in field and len(d["paras"]) > 1 and len(d["paras"][0]) <= 16 and START.search(d["paras"][0][0])
                    and not (author == "BB" and ("Karbala'i" in field and "Javad" in field or "Dayyan" in field))):
                people[(field, d["female"])].append(d)
        people = [(k, tuple(n for n in v[0]["names"] if n in ROOTS and n not in drop), v) for k, v in sorted(people.items())]
        people = [x for x in people if x[1]]
        texts = [d for x in people for d in x[2]]
        names = sorted({n for x in people for n in x[1]})
        F = {(d["pin"], n): found(d, n, strict) for d in texts for n in names}
        rate = {n: sum(bool(F[d["pin"], n]) for d in texts) / len(texts) for n in names}
        vote = [{n: -math.log(rate[n]) * k / len(ds) for n in names if (k := sum(bool(F[d["pin"], n]) for d in ds))} for _, _, ds in people]
        lab = [x[1] for x in people]
        total = lambda deal: sum(v.get(n, 0.0) for v, j in zip(vote, deal) for n in lab[j])
        groups = [[i for i, x in enumerate(people) if x[0][1] == f] for f in (False, True)]
        rng, seen, null = random.Random(20261214), total(range(len(people))), []
        for _ in range(9999):
            deal = list(range(len(people)))
            for g in groups:
                x = g[:]
                rng.shuffle(x)
                for i, j in zip(g, x):
                    deal[i] = j
            null.append(total(deal))
        hit = [(k, n, d, F[d["pin"], n]) for k, ns, ds in people for n in ns for d in ds if F[d["pin"], n]]
        mean = sum(null) / len(null)
        out[f"{author}: {version}"] = dict(recipients=len(people), texts=len(texts), texts_that_hit=len({d["pin"] for _, _, d, _ in hit}),
            recipients_that_hit=len({k for k, *_ in hit}), texts_that_also_name_them=len({d["pin"] for _, n, d, _ in hit if named(d, n)}), score=round(seen, 2), chance_mean=round(mean, 2), p=(1 + sum(x >= seen - 1e-9 for x in null)) / 10000)
        rows += [(author, version, d["pin"], k[0], n, " ".join(f), " ".join(d["paras"][0]), "yes" if named(d, n) else "no") for k, n, d, f in hit]
json.dump(out, open(c.HERE / "roots-after.json", "w"), indent=1)
with open(c.HERE / "roots-after-hits.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["author", "version", "pin", "recipient", "name", "words", "opening", "name_in_body"])
    w.writerows(rows)
for k, v in out.items(): print(k, v)
