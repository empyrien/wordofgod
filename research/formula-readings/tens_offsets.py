"""Audit every possible offset in the source work, including negative lags and zero.
python3 -B research/formula-readings/tens_offsets.py RAW OUT
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from numeral_advice import alphabet, records, write
from tens import STEMS, labels
from wall import EXCLUDED, families


def run(r, o):
    o.mkdir(exist_ok=True, parents=True)
    val, t = alphabet(r)
    lookup = {i: labels(x) for i, x in enumerate(t)}
    group = families(r)
    excluded = {group[f] for p, f, l, b, w in records(r, ("BB", "BH")) if p in EXCLUDED}
    # Count coverage through its interval endpoints, plus sparse exclusions and matches.
    delta = defaultdict(Counter)
    hits = defaultdict(Counter)
    check = defaultdict(Counter)
    for p, f, l, b, h in records(r, ("BB", "BH")):
        pos = [i for i, x in enumerate(h) if val[x] == 1002]
        invalid = [i for i, x in enumerate(h) if val[x] < 0]
        for i, x in enumerate(h):
            if not lookup[x] or i + 1 == len(h):
                continue
            k, _, _ = lookup[x]
            for mode in ("expanded", "bare") if t[x] == STEMS[k] else ("expanded",):
                for scope in ("all",) if group[f] in excluded else ("all", "other"):
                    key = p[:2], k, mode, scope
                    delta[key][-i] += 1
                    delta[key][len(h) - i] -= 1
                    for j in invalid:
                        delta[key][j - i] -= 1
                        delta[key][j - i + 1] += 1
                    for j in pos:
                        hits[key][j - i] += 1
                    check[key].update(
                        dict(
                            n=len(h) - len(invalid),
                            total=len(pos),
                            eligible=int(val[h[i + 1]] >= 0),
                            after=int(val[h[i + 1]] == 1002),
                        )
                    )
    summary = []
    neighborhood = []
    sizes = []
    for k in sorted(delta):
        dd = delta[k]
        hh = hits[k]
        base = 0
        covered = 0
        eligible = 0
        separate = Counter()
        mx = max(hh.values(), default=0)
        primary = hh[1]
        db = check[k]
        for i in range(min(dd), max(dd) + 1):
            base += dd.get(i, 0)
            if not base:
                continue
            observed = hh.get(i, 0)
            assert 0 <= observed <= base
            covered += base
            eligible += 1
            separate[observed] += 1
            if abs(i) <= 100:
                neighborhood.append([*k, i, base, observed])
            if i == 1:
                assert base == db["eligible"]
        total = sum(hh.values())
        assert base == 0 and covered == db["n"] and primary == db["after"] and total == db["total"]
        summary.append(
            [
                *k,
                db["eligible"],
                primary,
                covered,
                total,
                eligible,
                mx,
                sum(cnt for val, cnt in separate.items() if val >= primary),
            ]
        )
        for n, num in sorted(separate.items()):
            sizes.append([*k, n, num])
    fields = "panel group match sample "
    write(
        o,
        "tens-offsets",
        fields
        + "next_opportunities next_hits all_opportunities all_hits offsets maximum_hits at_least_next",
        summary,
    )
    write(o, "tens-neighbor", fields + "offset opportunities hits", neighborhood)
    write(o, "tens-offset-hits", fields + "hits offsets", sizes)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
