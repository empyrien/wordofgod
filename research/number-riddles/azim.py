"""How often texts to ‘Aẓím open with «العلي العظيم», against the Báb’s other texts with a recipient. Looked at afterwards.

python3 azim.py COLLECTION
"""
import json, sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
from predict import normalize
yes, no, his = [0, 0], [0, 0], []
for pin, row, raw in inventory.records(Path(sys.argv[1]), "BB"):
    who = row["Recipient"].strip()
    if not who:
        continue
    opening = " ".join(normalize(" ".join(inventory.paragraphs(raw)[:3])).split()[:30])
    hit = "العلي العظيم" in opening
    to_him = who.startswith(("Azim", "Shaykh 'Ali")) and "and" not in who and "," not in who
    (yes if to_him else no)[0] += hit
    (yes if to_him else no)[1] += 1
    if to_him and hit:
        his.append(pin)
K, n, N = yes[0] + no[0], yes[1], yes[1] + no[1]
p = sum(comb(K, k) * comb(N - K, n - k) for k in range(yes[0], min(K, n) + 1)) / comb(N, n)
out = {"to_azim": yes, "to_others": no, "texts": sorted(his), "fisher_one_sided_not_corrected": p}
(HERE / "azim.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(out)
