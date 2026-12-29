"""Second test and the checks made after the first. Usage: python3 after.py COLLECTION"""
import csv, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from find import norm, inventory, STARTS

rows = list(csv.DictReader((HERE / "scores.csv").open(encoding="utf-8")))
cand = ("BB00654", "BB00243", "BB00264")
ctl = [r for r in rows if r["text"].startswith("BB") and r["text"] not in cand]
M = ["verses", "prayer", "homily", "commentary"]
best = lambda r: max(float(r[m]) for m in M)
out = {}
# Would a known piece have passed the rule used for the candidates (best mode, all controls, Holm for three)?
power = {}
for m in M:
    ks = [r for r in rows if r["text"].startswith("day") and r["text"].endswith(m)]
    p = [(1 + sum(best(c) >= best(r) for c in ctl)) / (1 + len(ctl)) for r in ks]
    power[m] = f"{sum(x * 3 <= .05 for x in p)}/{len(p)} pass at p*3<=.05, {sum(x <= .05 for x in p)}/{len(p)} at p<=.05"
out["known pieces under the candidates' rule"] = power
r = next(r for r in rows if r["text"] == "BB00654")
x = float(r["commentary"])
kc = sorted(float(k["commentary"]) for k in rows if k["text"].startswith("day") and k["text"].endswith("commentary"))
out["BB00654 on commentary alone"] = {"score": x, "p": round((1 + sum(float(c["commentary"]) >= x for c in ctl)) / (1 + len(ctl)), 4),
    "lowest known commentary": kc[0], "median known": kc[len(kc) // 2]}

PAT = {"that Letter": r"(?<!\S)[وفبل]?ذلك الحرف(?!\S)", "number of Ha, or five times": r"عدد الها(?!\S)|خمس مره?(?!\S)"}
count, total = {}, {k: 0 for k in PAT}
pool = {r["text"] for r in rows}
root = {}
for pin, row, raw in inventory.records(Path(sys.argv[1]), "BB"):
    paras = [norm(p) for p in inventory.paragraphs(raw)]
    if pin == "BB00005":
        roots = {1: "اله", 2: "وحد", 3: "حد", 4: "حي", 5: "قوم", 6: "به", 7: "جل", 9: "جم", 11: "نو", 12: "قدم", 14: "قرب", 17: "علم"}
        for k, d in enumerate(roots):
            a, b = STARTS[5 * k + 3], STARTS[5 * k + 4]
            t = " ".join(paras[a - 1:b - 1])
            count[f"day {d} commentary"] = {n: len(re.findall(p, t)) for n, p in PAT.items()}
            if len(roots[d]) == 3:
                w = t.split(); root[f"day {d}"] = [sum(roots[d] in y for y in w), len(w)]
    elif pin in pool:
        t = " ".join(paras)
        c = {n: len(re.findall(p, t)) for n, p in PAT.items()}
        if pin in cand:
            count[pin] = c
            w = t.split(); root[pin + " عظم"] = [sum("عظم" in y or "عظيم" in y for y in w), len(w)]
        else:
            for n in PAT: total[n] += c[n] > 0
out["second test"] = {"counts": count, f"controls with any, of {len(ctl)}": total}
out["root of the name, words of all words"] = root
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
