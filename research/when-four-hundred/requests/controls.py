"""A fixed skip over one negation, and the sensitivity of two PI paragraph gaps."""

from collections import Counter, defaultdict
from itertools import product
from ask import j, frames, eligible, BARE, LET, HOME
from pairs import slots, base
from explicit import raw
from sunset import panels, BH


def calculate(w, x, letter):
    first = w[x]
    skip = int(first == "لا")
    advanced = w[x + skip] if x + skip < len(w) else ""
    return dict(
        n=1,
        literal=int(first.startswith(letter)),
        negated=skip,
        correct_after_negation=int(skip and advanced.startswith(letter)),
        # Post-score description of the Báb's 24 remaining cases after la.
        # These never enter either accuracy count as a change of rule.
        la_ilaha=int(skip and advanced == "اله"),
        la_ilaha_illa=int(skip and w[x + 1 : x + 3] == ["اله", "الا"]),
        corrected=int(advanced.startswith(letter)),
        missing=int(not advanced),
    )


def offsets(k, ps, bracketed):
    ranks = {}
    length = no_caption = no_short = neither = 0
    matches = defaultdict(lambda: defaultdict(list))
    for i, w in ps.items():
        bare = (k, i) not in bracketed
        body = len(w) > 5
        ranks[i] = (i, length, no_caption, no_short, neither)
        length += len(w)
        no_caption += bare
        no_short += body
        neither += bare and body
        if "قد" not in w:
            continue
        for x, d, tail, side, left in slots(w):
            if left != "قد":
                continue
            b = base(w[x], side)
            if b:
                matches[b, tail][side].append((i, x))
    for (b, t), sides in matches.items():
        for start, stop in product(sides["ه"], sides["ك"]):
            i, x = start
            h, y = stop
            a, r1, c1, s1, f1 = ranks[i]
            z, r2, c2, s2, f2 = ranks[h]
            yield dict(
                id=k,
                short=j.position(i, x),
                long=j.position(h, y),
                base=b,
                tail=t,
                paragraphs=abs(z - a),
                tokens=abs(r2 + y - r1 - x),
                without_bracketed=abs(c1 - c2),
                without_short=abs(s1 - s2),
                both=abs(f1 - f2),
            )


def run(opt):
    brackets = {(k, n) for k, n, p in raw(opt) if p.strip().startswith("[")}
    volumes = defaultdict(Counter)
    out = defaultdict(lambda: defaultdict(Counter))
    pairs = defaultdict(list)
    errors = []
    for g, k, ps, _ in panels(opt):
        bucket = "BH" if g in BH else g
        volumes[bucket].update(works=1, tokens=sum(map(len, ps.values())))
        if bucket in ("BB", "BH"):
            pairs[bucket].extend(offsets(k, ps, brackets))
        for n, w in ps.items():
            for x, kind, i in frames(w):
                if kind == BARE:
                    continue
                rec = calculate(w, x, LET[kind])
                out[bucket][kind].update(rec)
                out[bucket]["all"].update(rec)
                if eligible(g, k):
                    out["request_trial"][kind].update(rec)
                    out["request_trial"]["all"].update(rec)
                    if not rec["corrected"]:
                        errors.append(
                            dict(
                                id=k,
                                at=j.position(n, x),
                                request=w[i],
                                cue=w[x - 1],
                                expected=LET[kind],
                                first=w[x],
                                negated=rec["negated"],
                            )
                        )
    q = out["request_trial"]["all"]
    assert (q["n"], q["literal"], q["corrected"]) == (2941, 2685, 2935)
    assert len(errors) == 6
    j.save(
        opt.out / "controls.json",
        dict(
            sizes=volumes,
            counts=out,
            exceptions=errors,
            gaps=pairs,
            bracketed=len(brackets),
        ),
    )
    for bucket, counts in out.items():
        print(bucket, counts["all"])
    for bucket, li in pairs.items():
        print(
            bucket,
            len(li),
            [(r["id"], r["short"], r["long"]) for r in li if r["paragraphs"] == 50],
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    opt = j.args()
    if opt.out == j.HERE:
        opt.out = HOME
    assert calculate(["لا"], 0, "ت")["missing"] == 1
    assert calculate(["لا", "لا", "تمنع"], 0, "ت")["corrected"] == 0
    assert calculate(["لا", "تمنع"], 0, "ت")["corrected"] == 1
    run(opt)
