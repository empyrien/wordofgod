"""Plant every name in a shuffled stream and check that the scan finds it. Usage: selfcheck.py COLLECTION"""
import json, random, sys
from names import HERE, table
sys.path.insert(0, str(HERE))  # names.py puts the acrostic study's folder, with its own run.py, first
from run import found, material, plant, test_streams, tree
names, rng = table(), random.Random(1)
root, streams = tree(names), test_streams(material(sys.argv[1]))
out = {}
for t in (1, 2, 3, 4):
    lines = [s[3] for s in streams if s[0] == t]
    ok = 0
    for name in names:
        fit = [x for x in lines if len(x) >= len(name)]
        line = list(rng.choice(fit))
        rng.shuffle(line)
        ok += name in {h[0] for h in found(plant(line, name, t <= 2, rng), root, t <= 2)}
    out[t] = f"{ok} of {len(names)}"
(HERE / "selfcheck.json").write_text(json.dumps(out) + "\n")
print(out)
