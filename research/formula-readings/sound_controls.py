"""Grade originally composed exercises with answer-order control.
python3 -B sound_controls.py OUT
"""

import sys
from collections import Counter
from itertools import product
from pathlib import Path

from mercy import ENDINGS
from thirty import rows, write


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    fixed = Path(__file__).parent / "data"
    inp = {r["id"]: r for r in rows(fixed, "sound-controls")}
    seen = rows(fixed, "sound-ratings")
    names = tuple(ENDINGS.values())
    partners = ("السميع", "الرقيب")
    terms = tuple(ENDINGS)
    assert len(inp) == 24 and len(seen) == 192
    for r in seen:
        assert inp[r["frame"]]["am"].endswith("ام") and inp[r["frame"]]["im"].endswith("يم")
        assert r["name"] in names and (r["option_A"] == r["name"]) == (r["answer"] == "A")
    for j in range(1498, 1506):
        r = [e for e in seen if int(e["session"]) == j]
        assert sorted(e["frame"] for e in r) == sorted(inp)
        assert Counter((e["ending"], e["partner"]) for e in r) == Counter(
            {x: 6 for x in product(terms, partners)}
        )
    lookup = {(e["frame"], e["option_A"], e["partner"], e["ending"]): e["name"] for e in seen}
    assert len(lookup) == 192
    summary = []
    groups = []
    for panel in ["full", "restricted"]:
        keys = sorted(s for s in inp if panel == "full" or s not in ("03", "10"))
        for order in ("both", *names):
            variants = names if order == "both" else [order]
            for partner in partners:
                totals = Counter(
                    (lookup[z, a, partner, terms[0]], lookup[z, a, partner, terms[1]])
                    for z, a in product(keys, variants)
                )
                groups.append(
                    [panel, order, partner, *[totals[x] for x in product(names, repeat=2)]]
                )
                for cue in terms:
                    k = Counter(lookup[z, a, partner, cue] for z, a in product(keys, variants))
                    summary.append(
                        [
                            panel,
                            order,
                            partner,
                            cue,
                            k[names[0]],
                            k[names[1]],
                            k[ENDINGS[cue]],
                            sum(k.values()),
                        ]
                    )
    write(out, "sound-scores", "panel option_A neighbor cue allam alim agree n", summary)
    write(
        out,
        "sound-switches",
        "panel option_A neighbor both_allam follows_end opposite both_alim",
        groups,
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
