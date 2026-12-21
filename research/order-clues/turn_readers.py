"""Reader convergence after independent image reviews. See turn-controls-plan.md."""

import json, sys
from pathlib import Path
from epistle_openings import letters
from line_turns import moduli, as_written, raw_end
from number_lookup import write
from turn_capacity import rotate, checks, global_test


def loc(w, s):
    seq = s.split()
    return [j for j in range(len(w)) if list(w[j : j + len(seq)]) == seq]


def resolve(w, info):
    ends = [q + len(info["end"].split()) for q in loc(w, info["end"])]
    cont = loc(w, info["continuation"])
    both = sorted(set(ends).intersection(cont))
    return dict(left=ends, right=cont, both=both, position=both[0] if len(both) == 1 else None)


def main(paths):
    file = Path(__file__)
    source = json.loads(file.with_name("turn-review-words.json").read_text())
    ref = json.loads(file.with_name("line-turns.json").read_text())
    docs = letters(paths)
    raw = as_written(paths[0])
    items = []
    for original in ref["observations"]:
        i = original["i"]
        w = docs[i]["body"]
        al, be = [resolve(w, source[str(i)][k]) for k in ["alpha", "beta"]]
        a, b = al["position"], be["position"]
        init = original["end"]
        items.append(
            dict(
                i=i,
                original=init,
                alpha=al,
                beta=be,
                three_agree=(init == a == b),
                two_agree=a is not None and a == b,
                agreement=a if a is not None and a == b else None,
            )
        )
    checksums = {}
    for key in ("alpha", "beta", "agreement", "three_agree"):
        rows = []
        for it in items:
            i = it["i"]
            if i > 17:
                continue
            if key == "three_agree":
                end = it["original"] if it["three_agree"] else None
            elif key == "agreement":
                end = it["agreement"]
            else:
                end = it[key]["position"]
            if end:
                rows.append(dict(i=i, end=end, raw_end=raw_end(raw[i], end)))
        vec = [rotate(docs[y["i"]]["body"], y["end"], 0, False) for y in rows]
        real = [y["end"] for y in rows]
        checksums[key] = dict(
            plates=[y["i"] for y in rows],
            measurements=moduli(rows),
            score=checks(vec, real),
            ties=global_test(vec, real),
        )
    return dict(places=items, sets=checksums)


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
