"""Determine intersections without looking inside the reserved text."""

import json
import sys
from pathlib import Path
from collections import Counter
from states import ROLES, write, records, digest, key
from test_machine import sheets


def marks(root, out, tag, prefix):
    result = {}
    layouts = json.loads((out / f"{tag}-labels.json").read_text())
    for i, z in enumerate(layouts):
        assert digest((root / f"{tag}{i}.tsv").read_text()) == z["sha256"]
        for a in "ab":
            file = f"{prefix}{a}{i}.tsv"
            reads = (root / file).read_text().splitlines()
            ids = set()
            for line in reads:
                ident, t, begin, r, gloss = line.split("\t")
                assert ident in z["codes"] and ident not in ids
                ids.add(ident)
                k, role = z["codes"][ident]
                begin, r = int(begin), int(r)
                assert (t in ("P", "F") and 1 <= begin <= r <= 9) or (
                    t in ("L", "N") and begin == r == 0
                ), line
                q = result.setdefault(k, {}).setdefault(role, dict(id=ident, votes=[]))
                q["votes"].append([t, begin, r, gloss])
                if a == "b":
                    left = max(v[1] for v in q["votes"])
                    right = min(v[2] for v in q["votes"])
                    q["shared"] = max(0, right - left + 1) if right else 0
            assert ids == set(z["codes"])
    for role in ROLES:
        print(role, Counter(z[role]["shared"] for z in result.values()))
    write(out / f"{tag}-marks.json", result)
    return result


def compare(original, root, out):
    data = marks(root, out, "blind", "m")
    choices = json.loads((out / "screen.json").read_text())["choices"]
    order = sorted(
        data, key=lambda k: (-data[k]["key"]["shared"], -choices[k]["score"], key(k))
    )
    print([(k, data[k]["key"]["shared"]) for k in order])
    take = [k for k in order if data[k]["key"]["shared"] >= 6] or order[:1]
    # Also include genuine and false examples for calibration if too few for masking.
    filler = [k for k in sorted(data, key=key) if k not in take][
        : max(0, 6 - len(take))
    ]
    loc = {k: choices[k]["positions"] for k in take + filler}
    print("bridges", take, "fillers", filler)
    sheets(loc, records(original), root, out, 5, "join")
    write(out / "selection.json", dict(test=take, mask_only=filler))


if __name__ == "__main__":
    original, root, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    if len(sys.argv) > 4:
        marks(root, out, "join", "j")
    else:
        compare(original, root, out)
