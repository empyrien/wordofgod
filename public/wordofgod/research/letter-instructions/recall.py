"""How many paragraphs cited earlier for a letter or number reading are in the sample? Usage: python3 recall.py"""
import csv, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINK = re.compile(r"id=(B[BH]\d{5})&paragraph=(\d+)")
have = {(r["pin"], int(r["paragraph"])) for r in csv.DictReader((HERE / "places.csv").open(encoding="utf-8"))}
out = {}
for study in ("number-riddles", "letter-recipes", "letter-rank"):
    cited = {(a, int(b)) for a, b in LINK.findall((HERE.parent / study / "README.md").read_text(encoding="utf-8"))}
    near = {c for c in cited if any((c[0], c[1] + d) in have for d in (-1, 0, 1))}
    out[study] = {"cited": len(cited), "in_sample": len(cited & have), "within_one_paragraph": len(near), "missed": sorted(f"{a} {b}" for a, b in cited - near)}
(HERE / "recall.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: {x: y for x, y in v.items() if x != "missed"} for k, v in out.items()}))
