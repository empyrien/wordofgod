"""Collect the places with بعد beside حين. Usage: python3 places.py COLLECTION"""
import csv, json, random, re, sys
from run import HERE, SEED
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import normalize, paragraphs, records
from pathlib import Path

AFTER, WHILE = {"بعد", "وبعد", "فبعد", "لبعد", "البعد"}, {"حين", "الحين", "حينا"}
seen, rows = {}, []
for pin, _, raw in records(Path(sys.argv[1])):
    for k, text in enumerate(paragraphs(raw), 1):
        words = normalize(text).split()
        for i in range(len(words) - 1):
            if words[i] in AFTER and words[i + 1] in WHILE:
                key = " ".join(words[max(0, i - 5):i + 7])
                if key in seen:
                    seen[key]["repeats"] += 1
                    continue
                seen[key] = {"pin": pin, "paragraph": k, "repeats": 0, "form": " ".join(words[i:i + 2]),
                             "passage": " ".join([*words[max(0, i - 40):i], "[", *words[i:i + 2], "]", *words[i + 2:i + 42]])}
                rows.append(seen[key])
litany = re.compile(r"قبل (ال)?حين (و )?\[")
rows = [r for r in rows if not litany.search(r["passage"])]
print(len(rows), sum(r["repeats"] for r in rows), {a: sum(r["pin"].startswith(a) for r in rows) for a in ("BB", "BH")})
rng = random.Random(SEED)
drawn = rng.sample(rows, min(80, len(rows)))
for n, row in enumerate(drawn, 1):
    row["number"] = n
with open(HERE / "places.csv", "w", newline="") as f:
    out = csv.DictWriter(f, ["number", "pin", "paragraph", "form", "repeats", "passage"])
    out.writeheader()
    out.writerows(rows)
(HERE / "reader-sheet.json").write_text(json.dumps([{"number": r["number"], "passage": r["passage"]} for r in drawn], ensure_ascii=False, indent=1) + "\n")
