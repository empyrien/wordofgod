"""Which four-letter words can contain literal هو at the specified totals?"""

import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product
from stage import read
from positions import val
from partners import alpha

NOTE = re.compile(
    r"حروف|حرف|ارقام|عدد|هندس|مراتب|الفات|ايقغ|استنطاق|جمعه|باطن|محتجب|اول و اخر|عشر[هة]"
)


def run(files, proof=None):
    output = {}
    for role, cache in files.items():
        four = Counter()
        hits = defaultdict(list)
        for k, i, t in read(cache):
            for s in t.split():
                if len(s) != 4:
                    continue
                four[s] += 1
                if val(s) in (121, 1111) and s[1:3] == "هو" and NOTE.search(t):
                    hits[s].append((k, i))
                    if proof and val(s) == 121:
                        j = t.find(s)
                        print(k, i, t[max(0, j - 64) : j + 62], file=proof)
        scorable = Counter({w: n for w, n in four.items() if val(w) > 0})
        out = {"types": len(four), "scorable": len(scorable)}
        for goal in [1111, 121]:
            rows = {w: n for w, n in scorable.items() if val(w) == goal}
            inside = {w: n for w, n in rows.items() if w[1:3] == "هو"}
            out[goal] = dict(
                types=len(rows),
                all_matching=dict(sorted(rows.items())),
                inner=inside,
                marked_paragraphs={s: len(set(hits[s])) for s in inside},
                exhaustive=sorted(
                    x + "هو" + y for x, y in product(alpha, repeat=2) if val(x + "هو" + y) == goal
                ),
            )
        balanced = {w: n for w, n in scorable.items() if val(w[0] + w[-1]) == 100 * val(w[1:3])}
        out["ratio100"] = dict(
            types=len(balanced),
            tokens=sum(balanced.values()),
            forms=dict(sorted(balanced.items())),
        )
        output[role] = out
    return output


if __name__ == "__main__":
    proof = open(sys.argv[4], "w", encoding="utf8") if len(sys.argv) > 4 else None
    result = run({"primary": sys.argv[1], "commentary": sys.argv[2]}, proof)
    Path(sys.argv[3]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
