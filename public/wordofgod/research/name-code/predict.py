"""Write the names that the rule predicts for the manuscript headings, with the share of all plain two-part names that fit.

python3 predict.py COLLECTION
"""
import collections, csv, importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("name_code", HERE / "code.py")
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
PLACES = "BH01513 BH00141 BH00183 BH01432 BH02357 BH03530 BH01231 BH00624 BH01975 BH04417 BH09158".split()
texts = X.load(sys.argv[1])
everyone = collections.Counter(p for t in texts for p in t["pairs"])
total = sum(everyone.values())
single = collections.Counter(n for t in texts for n in t["single"])
rows = []
for q, pin in enumerate(PLACES, 1):
    t = next(t for t in texts if t["pin"] == pin)
    for (a, b), (k, context) in t["codes"].items():
        if k == "plain" or not any(w in ("يا", "ان") for w in context.split()[:3]):
            continue
        if k == "letters":
            fit = [(n, c) for n, c in single.most_common() if X.fits(n, a[1] + b[1])]
            share = sum(c for _, c in fit) / sum(single.values())
            names = [n for n, _ in fit]
        else:
            fit = [(p, c) for p, c in everyone.most_common() if X.found({"full": {p}}, a, b, k)]
            share = sum(c for _, c in fit) / total
            names = [" ".join(p) for p, _ in fit]
        rows.append(dict(id=f"q{q:02}", pin=pin, kind=k, coded=f"{a[1]} قبل {b[1]}", context=context, predicted="، ".join(names[:8]), share_of_names=round(share, 4)))
with open(HERE / "predictions.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0], lineterminator="\n"); w.writeheader(); w.writerows(rows)
