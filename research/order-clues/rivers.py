"""Four liquid words in order. Every matching prefix enters the prediction test.
A full-list search and a prefix test have different denominators. All tokens from
the pinned Arabic-script transcriptions with detached waw joined.
"""

import sys
from collections import Counter, defaultdict
from bisect import bisect_left
from itertools import permutations
from end361 import panels, collected
from number_lookup import write
from kawthar import load

KEY = "BB00007"
RIVERS = "WMHV"
RANK = {"D": "WMHV", "U": "VHMW", "Q": "WMVH", "rQ": "HVMW"}
assert RANK["rQ"] == RANK["Q"][::-1]
ALL = ["".join(t) for t in permutations(RIVERS)]
A = {"W": ["ماء"], "M": ["لبن"], "H": ["عسل"], "V": ["خمر", "خمرة", "خمره"]}
AR_FORMS = ("", "و", "ف", "ب", "وب", "فب", "ك", "وك", "فك", "ل", "ول", "فل")
P = {"W": ["اب"], "M": ["شير"], "H": ["عسل", "انگبين"], "V": ["شراب", "باده", "مي"]}
PR_FORMS = ("", "و", "ب", "وب")
CUE = {
    p + art + t: v
    for v, t in [("U", "صعود"), ("D", "نزول")]
    for art in ("", "ال")
    for p in AR_FORMS
}
CUE.update({p + "ل" + t: v for v, t in [("U", "صعود"), ("D", "نزول")] for p in ("ل", "ول", "فل")})


def forms(a=A):
    dest = {}
    for label, ls in a.items():
        for w in ls:
            if a is A:
                for t in (w, "ال" + w):
                    for s in AR_FORMS:
                        dest[s + t] = label
                for x in ("لل", "ولل", "فلل"):
                    dest[x + w] = label
            else:
                for s in PR_FORMS:
                    dest[s + w] = label
    return dest


AR = forms()
PE = forms(P)


def citations(w, qgrams, pre):
    return [
        j
        for j, t in enumerate(w)
        if (t in pre and tuple(w[j : j + 6]) in qgrams)
        or (t in ("مثل", "ومثل", "فمثل") and w[j + 1 : j + 2] == ["الجنة"])
    ]


def event_before(j, events, dist=80):
    i = bisect_left(events, j)
    return events[i - 1] if i and j - events[i - 1] <= dist else None


def state():
    return dict(
        total=Counter(),
        prefix=defaultdict(Counter),
        conditional=defaultdict(Counter),
        completion=Counter(),
        seen=Counter(),
        calls=[],
        full=[],
        by_work=set(),
        repeats=Counter(),
        windows=Counter(),
        reciprocal=[],
    )


def use(w, loc, cues, q, hits, k, d, width):
    indices = []
    for ii, (a, x) in enumerate(hits):
        d["total"][x] += 1
        mark = event_before(a, cues)
        cue = CUE[w[mark]] if mark is not None else "-"
        quote = event_before(a, q) is not None
        letters = [x]
        pos = [a]
        different = [x]
        rep = False
        for jj in range(ii + 1, len(hits)):
            b, y = hits[jj]
            if b - a >= width:
                break
            if y not in different:
                different.append(y)
            if len(letters) < 4 and y != letters[-1]:
                pos.append(b)
                letters.append(y)
            elif len(letters) < 4:
                rep = True
            if len(different) == 4:
                break
        if len(different) == 4:
            d["windows"]["".join(different)] += 1
        if len(letters) < 2:
            continue
        s = "".join(letters)
        ab = s[:2]
        pred = RANK["Q"] if quote else RANK.get(cue, RANK["D"])
        d["prefix"][ab]["entries"] += 1
        d["prefix"][ab][s] += 1
        if len(set(s)) == 4:
            d["completion"][s] += 1
            d["seen"][("Q" if quote else cue) + ":" + s] += 1
            d["by_work"].add(k)
            d["repeats"]["repeated_before_completion" if rep else "first_four"] += 1
            d["full"].append(
                [k, *loc(a), s, cue, quote, [p - a for p in pos], [w[j] for j in pos], rep]
            )
            indices.append((a, pos[-1], s, cue))
        for cond, ordr in [("U", "VHMW"), ("D", "WMHV"), ("Q", "WMVH"), ("rQ", "HVMW")]:
            if ab != ordr[:2]:
                continue
            for cat, apply in [
                ("no_cue_needed", True),
                ("with_cue", cue == cond),
                ("q_text", quote),
                ("assigned", ordr == pred),
                ("uncued_not_q", cue == "-" and not quote),
            ]:
                if not apply:
                    continue
                t = d["conditional"][cond + "_" + cat]
                t["starts"] += 1
                t["third"] += s[:3] == ordr[:3]
                t["both"] += s == ordr
                t["missing"] += len(s) < 4
                if cat in ("with_cue", "q_text"):
                    d["calls"].append(
                        [
                            k,
                            *loc(a),
                            cue,
                            quote,
                            ordr,
                            s,
                            [b - a for b in pos],
                            [w[b] for b in pos],
                        ]
                    )
    for i, (a, end, s, c) in enumerate(indices):
        for b, y, op, o in indices[i + 1 :]:
            if b - a > 500:
                break
            if b > end and s == op[::-1]:
                d["reciprocal"].append([k, *loc(a), s, c, *loc(b), op, o, b - a])


def run(paths):
    qgrams = set()
    for kind, src, mark in (("simple", paths[0], paths[2]), ("uthmani", paths[1], paths[1])):
        q, _ = load(src, mark, kind)
        verse = q["47.15"]
        qgrams.update(tuple(verse[i : i + 6]) for i in range(len(verse) - 5))
    fst = {x[0] for x in qgrams}
    out = defaultdict(lambda: defaultdict(state))
    for k, w, _, loc in collected(panels(*paths[3:])):
        who = "K" if k == KEY else k[:2]
        q = None
        for language, labels in [("ar", AR), ("fa", PE)]:
            hits = [(i, labels[t]) for i, t in enumerate(w) if t in labels]
            if not hits:
                continue
            if q is None:
                q = citations(w, qgrams, fst)
                cues = [i for i, t in enumerate(w) if t in CUE]
            for span in [80, 240]:
                use(w, loc, cues, q, hits, k, out[language + "_" + str(span)][who], span)
    for w in out.values():
        for d in w.values():
            d["by_work"] = len(d["by_work"])
            for key in ["windows", "completion"]:
                d[key] = {k: d[key][k] for k in ALL}
    return dict(
        note="Zero-omitted. K is the exposed commentary. BB excludes the entire work. Q flag uses only a 6-token n-gram start or the two-word introduction in the preceding 80, separate from the orientation cue. A gram may overlap the list so Q is descriptive. Prefix outcomes allow immediate repeats only, fail at any other return. Windows skip all repeats. Positions 1-based. Persian forms include severe homographs.",
        forms={"ar": AR, "fa": PE, "directions": CUE},
        measurements=out,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:-1]), sys.argv[-1])
