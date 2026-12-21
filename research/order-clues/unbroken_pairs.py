"""Account for false alerts and count competing forms in the full comparison stream."""

from collections import Counter
import sys
from verbs import rows
from matched_language import suspicion
from read_streams import family
from number_lookup import write
from intact_spans import load


def variety(w):
    return {w, w.rstrip("ا")} if w.endswith("ا") else {w, w + "ا"}


def run(paths):
    picks = {("BB00373", 2), ("BB00003", 5361)}
    headings = {}
    examples = {}
    patterns = [
        tuple(q.split())
        for q in (
            "ربا ولا مربوب",
            "الها ولا مالوه",
            "حقا ولا مذكور",
            "عليما ولا معلوم",
            "قديرا ولا مقدور",
            "ذاكرا ولا مذكور",
            "حقا ولا محقوق",
        )
    ]
    accepted = {
        (a, b, c): i
        for i, (a0, b, c0) in enumerate(patterns)
        for a in variety(a0)
        for c in variety(c0)
    }
    assert len(accepted) == 28
    results = [[] for _ in patterns]
    marked = {
        (t["pin"], t["paragraph"]): t
        for t in load("matched-language-ledger.json.gz")["cases"]
        if any(a["alert"] for a in t["tests"].values())
    }
    assert len(marked) == 15
    group = []
    for _, k, n, w in rows(*paths):
        if (k, n) in picks:
            a = [w[i : i + 5] for i in range(0, len(w), 5)]
            assert len(a) == 19 and all(len(u) == 5 for u in a)
            score = [suspicion(a[j - 1 : j + 2], 3) for j in range(1, len(a) - 1)]
            headings[k] = dict(
                n=n,
                pairs=[r[-2:] for r in a],
                checked=score,
                flags=[i + 2 for i, t in enumerate(score) if t["alert"]],
                repeat=[i + 1 for i, u in enumerate(a) if u[-2] == u[-1]],
            )
        if (k, n) in marked:
            t = marked[k, n]
            i = t["start"] - 1
            h = t["width"]
            u = [w[j : j + h] for j in range(i, i + 4 * h, h)]
            combos = dict(
                B=[u[0], u[1], u[3]],
                C=[u[0], u[2], u[3]],
                D=[u[0], u[1][: t["split"]] + u[2][t["split"] :], u[3]],
            )
            alert = [j for j, a in combos.items() if suspicion(a)["alert"]]
            assert alert == [j for j in "BCD" if t["tests"][j]["alert"]], (k, n, alert)
            examples[k] = dict(
                paragraph=n,
                pos=i + 1,
                width=h,
                labels=alert,
                original_rows=[i + 1 + j * h for j in range(4)],
            )
        if k == "BB00110" and n in (25, 33, 34):
            indices = [i + 1 for i, t in enumerate(w) if t in ("سبحان", "وسبحان")]
            group.append(
                dict(
                    paragraph=n,
                    indices=indices,
                    words=len(w),
                    titles=[w[i + 2 : i + 4] for i in indices],
                )
            )
        for j, t in enumerate(w[1:-1], 1):
            if t != "ولا":
                continue
            s = w[j - 1 : j + 2]
            if s in accepted:
                ix = accepted[s]
                results[ix].append(
                    dict(pin=k, family=family(k), n=n, pos=j, words=s, exact=s == patterns[ix])
                )
    assert len(examples) == len(marked) and len(headings) == 2
    return dict(
        alerts=examples,
        headings=headings,
        three_words=[
            dict(
                term=p,
                counts=Counter(t["pin"][:2] for t in a),
                exact=sum(t["exact"] for t in a),
                families=len({t["family"] for t in a}),
                positions=a,
            )
            for p, a in zip(patterns, results)
        ],
        praises=group,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
