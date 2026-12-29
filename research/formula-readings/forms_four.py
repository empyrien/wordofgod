"""Four forms of a name. Search the stronger version before testing broader readings.
python3 -B forms_four.py RAW OLDER OUT PRIVATE
"""

import csv
import sys
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

from four_given import books
from name_indices import person
from numeral_advice import write


def run(raw, older, o, d):
    for folder in o, d:
        folder.mkdir(exist_ok=True, parents=True)
    entries = defaultdict(list)
    for r in csv.DictReader((o / "before-names.csv").open()):
        if "A" in r["order"]:
            entries[r["work"]].append(r)
    source = "ذات الله و كينونيته الباقية و".split()
    data = []
    context = []
    for p, f, l, w, ref in books(raw, older):
        if p not in entries:
            continue
        blocked = {
            t for a in entries[p] for t in range(int(a["marker_at"]) - 2, int(a["marker_at"]) + 1)
        }
        for a, b in combinations(entries[p], 2):
            x = int(a["marker_at"]) - 2
            y = int(b["marker_at"]) - 2
            if y - x > 150 or a["order"] == b["order"]:
                continue

            def norm(s):
                return s.replace("N", "M")

            alt = norm(a["order"]) == norm(b["order"])
            left = max(0, x - 150)
            while left and ref(left - 1) == ref(x):
                left -= 1
            simple = [
                (i, person(w[i]), ref(i))
                for i in range(left, x)
                if i not in blocked and person(w[i])
            ]

            def ma(near, nb):
                return sum(
                    t == "A"
                    and s in nb
                    and (par == ref(y) == ref(x) == par2 if near else x - i <= 150)
                    for (i, s, par), (j, t, par2) in combinations(simple, 2)
                )

            # After the second three-token name, require both words of each title within 40.
            def title(z):
                return [
                    i + 1
                    for i in range(y + 3, min(y + 42, len(w) - 1))
                    if w[i] in (z, "و" + z) and w[i + 1] == "الحي"
                ]

            u = title("طلعة") + title("طلعه")
            v = title("حروف")
            lead = int(
                any(
                    w[i : i + 4] == ["لا", "اله", "الا", "هو"] for i in range(max(0, x - 20), x - 3)
                )
            )
            gap = w[x + 3 : y]
            fixed = "".join("1" if t == s else "0" for t, s in zip(gap, source))
            text = " ".join(w[left : y + 43])
            lab = (
                "alias-only"
                if alt
                else ("equivalent" if "N" in a["order"] + b["order"] else "literal")
            )
            tail = [" ".join(map(str, z)) for z in (u, v)]
            data.append(
                [
                    p,
                    ref(x),
                    ref(y),
                    x + 1,
                    y + 1,
                    y - x,
                    a["order"],
                    b["order"],
                    lab,
                    int(y < x + 3),
                    ma(True, "M"),
                    ma(False, "M"),
                    ma(True, "MN"),
                    ma(False, "MN"),
                    lead,
                    fixed,
                    int(gap[:2] == source[:2]),
                    *tail,
                    int(any(q < z for q in u for z in v)),
                    sha256(text.encode()).hexdigest(),
                ]
            )
            context.append(
                [
                    p,
                    x + 1,
                    y + 1,
                    " ".join(str(i + 1) + "." + s for i, s, t in simple),
                    " ".join(w[left:x]),
                    " ".join(w[x : y + 3]),
                    " ".join(w[y + 3 : y + 43]),
                ]
            )
    assert len(data) == 9 and sum(r[-2] for r in data if r[0] == "BH00394") == 1
    write(
        o,
        "before-both",
        "work first_para last_para first_start second_start distance order1 order2 mode overlap simple_same simple_150 variant_same variant_150 oneness between initial_pair countenance letters ordered sha256",
        data,
    )
    write(d, "before-both-review", "work first_start second_start simple prior pair after", context)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
