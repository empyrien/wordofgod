"""Added after the result: where درويش stands in the poems. Usage: pen_name.py COLLECTION"""
import json, sys
from names import HERE, fold
sys.path.insert(0, str(HERE))
from run import material
from streams import show
POEMS = """BH00108 BH00115 BH01007 BH01380 BH01838 BH01966 BH02000 BH02406 BH02479 BH02846 BH02867 BH03230 BH03242 BH03843
BH04998 BH05338 BH11587 BH11895""".split()
d, out = fold("درويش"), []
for t in material(sys.argv[1]):
    if t["pin"] in POEMS:
        at = [i + 1 for i, u in enumerate(t["units"]) if any(w[:5] == d for w in u)]
        out.append(dict(text=t["pin"], units=len(t["units"]), darvish_in_unit=at, last_two=any(i >= len(t["units"]) - 1 for i in at)))
        print(out[-1], [" ".join(show(w) for w in t["units"][i - 1]) for i in at])
(HERE / "pen-name.json").write_text(json.dumps(out, indent=1) + "\n")
