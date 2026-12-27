"""Can a size rule predict the break between band and centre?
python3 -B capacity.py RAW OLDER PM OUT PRIVATE [COLLECTION]
"""

import sys
from fractions import Fraction as Fr
from pathlib import Path
from statistics import median

from diameter import ENDINGS, TARGET, attach, letters, prepared, sample, write
from invocations import tag


def train(raw, older, pm):
    d = {p: attach(t) for p, t in sample(raw, older, pm) if p in ENDINGS or p == "PM142"}
    d[TARGET] = "بسمه المظلوم المسجون".split() + d.pop("PM142")
    if d["BH08016"][0] == "هوالله":
        d["BH08016"][:1] = ["هو", "الله"]
    p = d["BH08851"]
    i = p.index("احفظ")
    if p[i + 1] == "هذا":
        p[i + 1 : i + 1] = ["يا", "الهي"]
    result = {}
    for p, w in d.items():
        stop = "يا مالك الاسماء" if p == TARGET else ENDINGS[p][1]
        at = len(" ".join(w)[: " ".join(w).index(stop)].split())
        before = letters(w[:at])
        after = letters(w[at:])
        result[p] = (w, at, before, after, Fr(before**2, after), Fr(before, before + after))
    return result


def predict(train, w):
    target = median([a[4] for a in train])
    lo = min(a[5] for a in train)
    hi = max(a[5] for a in train)
    n = letters(w)
    z = 0
    choices = []
    control = []
    for k, s in enumerate(w[:-1], 1):
        z += len(s)
        choices.append((abs(Fr(z * z, n - z) - target), k))
        if lo <= Fr(z, n) <= hi:
            control.append(k)
    return target, min(choices)[1], control


def goal(breaks, w, k=0):
    ratio, idx, null = predict(breaks, w)
    observed = abs(idx - k) if k else -1
    equal = sum(abs(q - k) <= observed for q in null) if k else -1
    return [
        len(w),
        letters(w),
        str(ratio),
        idx,
        letters(w[:idx]),
        tag(" ".join(w[idx : idx + 5])),
        observed,
        len(null),
        equal,
        (" ".join(w[idx : idx + 5])),
    ]


sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "partial-inventory"))


def khavar(folder):
    import inventory as inv

    for pin, _, text in inv.records(folder, "BH"):
        if pin == "BH00234":
            title, first, last = inv.paragraphs(text)[70:73]
            assert title.startswith("هو المشرق") and last.endswith("انتهی")
            noend = last.rsplit(" ", 1)[0]
            return [
                ("all", title + " " + first + " " + last),
                ("no_end", title + " " + first + " " + noend),
                ("brl_extent", first + " " + last),
                ("no_frame", first + " " + noend),
                ("first", first),
                ("title_first", title + " " + first),
            ]
    raise ValueError("BH00234 not available")


def main(raw, older, pm, out, priv, new=None):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    d = train(raw, older, pm)
    data = []
    detail = []
    for p, (w, k, b, a, r, _) in sorted(d.items()):
        q = goal([v for u, v in d.items() if u != p], w, k)
        data.append([p, k, b, a, str(r), *q[:-1]])
        detail.append([p, q[-1], " ".join(w[k : k + 5])])
    cols = "words letters estimate guess positions digest error alternatives as_close"
    write(out, "capacity-known", "work boundary before after ratio " + cols, data)
    write(priv, "capacity-reading", "work proposed actual", detail)
    if new is not None:
        alternatives = []
        proposals = []
        for title, rawtext in khavar(new):
            w = attach(prepared(rawtext.split()))
            q = goal(list(d.values()), w)
            print(title, tag(" ".join(w)), q, flush=True)
            alternatives.append([title, tag(" ".join(w)), *q[:-1]])
            proposals.append([title, q[-1]])
        write(out, "capacity-forecast", "extent text " + cols, alternatives)
        write(priv, "capacity-proposed", "extent phrase", proposals)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
