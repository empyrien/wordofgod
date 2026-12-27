"""Join the reserved-word judgments, with both arms and all alternatives.
python3 -B score_endings.py OUT
"""

import sys
from collections import defaultdict
from pathlib import Path

from score_stages import rows, write


def main(out):
    votes = {(r["unit"], r["line"]): r["grade"] for r in rows("ending-votes")}
    order = ["1234", "2134", "3412", "4321"]
    ix = defaultdict(dict)
    for r in rows("stage-endings"):
        group, arm = r["packet"], r["unit"][0]
        ix[group][r["order"], arm] = votes[r["unit"], r["line"]]
    assert len(ix) == 11 and len(votes) == 88
    results = []
    for k, u in sorted(ix.items()):
        grades = ["".join(u[o, c] for c in "WS") for o in order]
        results.append(
            [
                k,
                "negative" if k in ["S12", "S24"] else "ordinary",
                *grades,
                int(grades[0] == "YY" and grades.count("YY") == 1),
            ]
        )
    write(out, "ending-results", "packet type actual switch pairs reverse unique", results)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
