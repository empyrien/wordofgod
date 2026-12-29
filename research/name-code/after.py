"""Checks made after the test had been scored. Nothing here is a test of the rule.

python3 after.py COLLECTION
"""
import csv, importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("name_code", HERE / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
rows = {h: list(csv.DictReader(open(HERE / f"{h}.csv", encoding="utf-8"))) for h in ("dev", "test")}


def tail(ps):
    d = [1.0]
    for p in ps:
        d = [(d[i] if i < len(d) else 0) * (1 - p) + (d[i - 1] * p if i else 0) for i in range(len(d) + 1)]
    return d


def power(ps, excess, alpha=.0125):
    crit = next(h for h in range(len(ps) + 2) if X.poisson_binomial(ps, h) <= alpha)
    return round(sum(tail([p + (1 - p) * excess for p in ps])[crit:]), 2)


out = {}
plain = [r for r in rows["test"] if r["kind"] == "plain"]
f, e = sum(int(r["found"]) for r in plain), sum(float(r["chance"]) for r in plain)
excess = (f - e) / (len(plain) - e)
out["names_written_in_full_with_qabl_found_again"] = dict(codes=len(plain), found=f, expected=round(e, 1), excess_rate=round(excess, 3))
for k in ("nabil", "initial", "letters"):
    ps = [float(r["chance"]) for r in rows["test"] if r["kind"] == k]
    out[k] = dict(power_at_that_excess=power(ps, excess), power_at_30_percent=power(ps, .3))
both = [r for h in rows.values() for r in h if r["kind"] in ("nabil", "initial", "letters")]
out["both_halves_all_three_coded_kinds"] = dict(codes=len(both), found=sum(int(r["found"]) for r in both), expected=round(sum(float(r["chance"]) for r in both), 1),
                                                note="not a test, the development half had been seen")

# The catalogue's recipient, where a coded name is addressed with «يا» in a text with one such name
fit = {}
listing = []
for t in X.load(sys.argv[1]):
    who = X.K.recipient(t["recipient"])
    here = [(a, b, k, c) for (a, b), (k, c) in t["codes"].items() if k != "plain" and "يا" in c.split()[:3]]
    if not who or len(here) != 1:
        continue
    a, b, k, c = here[0]
    names = who[0]
    seen = {"full": {(x, y) for x in names for y in names if x != y and names.index(x) < names.index(y)}, "single": set(names)}
    ok = X.found(seen, a, b, k)
    fit.setdefault(k, [0, 0]); fit[k][0] += ok; fit[k][1] += 1
    listing.append((t["pin"], t["recipient"], c, ok))
out["catalogue_recipient_fits"] = {k: f"{v[0]} of {v[1]}" for k, v in fit.items()}
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
with open(HERE / "catalogue.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["pin", "catalogue_recipient", "coded_address", "fits"]); w.writerows(listing)
print(json.dumps(out, ensure_ascii=False, indent=1))
for l in listing: print(l)
