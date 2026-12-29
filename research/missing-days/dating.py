"""Where do the late expressions of BB00654 stand in the catalogue's periods? Usage: python3 dating.py COLLECTION"""
import csv, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from find import norm, inventory, pairs

PAT = {"من يظهره الله": r"(?<!\S)\S{0,2}من يظهره الله", "نقطة البيان": r"(?<!\S)\S{0,2}نقطه البيان",
       "الواحد الأول": r"(?<!\S)\S{0,2}الواحد الاول", "كتاب called البيان, with اوتوا": r"اوتوا البيان"}


def main():
    table, rows = {}, []
    for pin, row, raw in inventory.records(Path(sys.argv[1]), "BB"):
        paras = [norm(p) for p in inventory.paragraphs(raw)]
        t = " ".join(paras)
        found = [k for k, p in PAT.items() if re.search(p, t)]
        if any(re.search(r"بسم الله ال(ا\S{2,3}) ال\1(?!\S)", p) for p in paras[:3]):
            found.append("doubled name after the basmala")
        period = row["Period"] or "none given"
        x = table.setdefault(period, {"texts": 0, **{k: 0 for k in PAT}, "doubled name after the basmala": 0, "three or more": 0})
        x["texts"] += 1
        for k in found:
            x[k] += 1
        x["three or more"] += len(found) >= 3
        if len(found) >= 3:
            rows.append([pin, row["Title"], period, len(found), "; ".join(found)])
    (HERE / "dating.json").write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (HERE / "dating.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(["text", "title", "catalogue period", "expressions", "which"]); w.writerows(sorted(rows, key=lambda r: (r[2], r[0])))
    print(json.dumps(table, ensure_ascii=False, indent=1))
    for r in rows:
        if r[2] < "D" : print(r)

if __name__ == "__main__":
    main()
