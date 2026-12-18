"""Count the second reading. Usage: python3 longer_score.py"""
import csv, json
from names import Path
from tests import fisher, upper

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader((HERE / "longer.csv").open(encoding="utf-8")))
read = [{r["id"]: r for r in map(json.loads, (HERE / f"longer-{k}.jsonl").read_text(encoding="utf-8").splitlines())} for k in (1, 2)]
first = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
IMAM = {"B009", "B015", "B080"}
unnamed = set(first["the Báb"]["unnamed"]) | set(first["Bahá’u’lláh"]["unnamed"]) | {"B090"}
out = {"items read": len(read[0]), "same answer": sum(read[0][i]["reads"] == read[1][i]["reads"] for i in read[0])}
table = []
for r in rows:
    votes = [bool(b.get(r["id"], {}).get("reads")) for b in read]
    table.append({**r, "votes": sum(votes), "named": r["case"] not in unnamed, "found": [b[r["id"]] for b, v in zip(read, votes) if v]})
for label, need in (("both readers", 2), ("either reader", 1)):
    for group, keep in (("sentence names no letter", lambda t: not t["named"]), ("all cases", lambda t: True), ("his own answers, sentence names no letter", lambda t: not t["named"] and t["case"] not in IMAM)):
        n = {p: [t for t in table if t["case"][0] == p and keep(t)] for p in "BA"}
        k = {p: [t["case"] for t in n[p] if t["votes"] >= need] for p in "BA"}
        out[f"{label}, {group}"] = {"the Báb": f"{len(k['B'])} of {len(n['B'])}", "Bahá’u’lláh": f"{len(k['A'])} of {len(n['A'])}",
                                    "p": round(fisher(len(k["B"]), len(n["B"]), len(k["A"]), len(n["A"])), 4), "cases": sorted(k["B"] + k["A"])}
(HERE / "longer-result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
with (HERE / "letter-readings.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow("case sentence votes names_a_letter word rule quote".split())
    for t in sorted(table, key=lambda t: t["case"]):
        for f in t["found"]:
            w.writerow([t["case"], t["sentence"], t["votes"], t["named"], f["word"], f["rule"], f["quote"]])
print(json.dumps(out, ensure_ascii=False, indent=1))
