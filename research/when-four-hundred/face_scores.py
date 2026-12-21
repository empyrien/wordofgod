"""Grammatical and numerical readings of the visible subject."""

from collections import Counter, defaultdict
from face import selections
from horizon import ALT, V
from horizon_scores import letter_form, tally
from dots import first
from measure import number
from score import sign_tail


def score(tab, duos, ans):
    answers = []
    for r in tab:
        x = ans[r["id"], r["at"]]
        answers.append(
            {k: r[k] for k in ("id", "at", "kind")}
            | dict(
                actual=x,
                hit=int(x == r["guess"]),
                near_hit=int(x == r["near"]),
                stem=letter_form(x),
                plus=int(x == V["+"]),
                minus=int(x == V["-"]),
            )
            | {s: int(x == s + ("ت" if r["sign"] == "+" else "")) for s in ALT}
        )
    rows = [r | s for r, s in zip(tab, answers, strict=True)]
    both = []
    by_scope = defaultdict(list)
    for r in duos:
        a, b = ans[r["first"], r["at"]], ans[r["second"], r["there"]]
        delta = number(a, b)
        sign = r["sign"]
        actual = a + " " + b
        hit = int(actual == r["guess"])
        signed = int(delta == (400 if sign == "+" else -400))
        f = int(a + "ت" == b if sign == "+" else b + "ت" == a)
        row = {k: r[k] for k in ("scope", "first", "at", "second", "there")} | dict(
            actual=actual,
            hit=hit,
            signed=signed,
            delta=delta,
            final_t=f,
            plus=int(a == b == V["+"]),
            minus=int(a == b == V["-"]),
        )
        for s in ALT:
            row[s] = int((a, b) == ((s, s + "ت") if sign == "+" else (s + "ت", s)))
        both.append(row)
        by_scope[r["scope"]].append(
            row
            | dict(
                id=r["first"],
                masked=r["frame"],
                same=int(bool(letter_form(a)) and letter_form(a) == letter_form(b)),
                sign=sign,
            )
        )
    info = {}
    alts = ("plus", "minus", *ALT)
    for key, ls in by_scope.items():
        info[key] = dict(
            accuracy=tally(ls, "hit", alts),
            numeric=sum(r["signed"] for r in ls),
            single_t=sum(r["final_t"] for r in ls),
            same=sum(r["same"] for r in ls),
            directions=Counter(r["sign"] for r in ls),
        )
    items = {}
    for name, rs in selections(rows):
        for kind in ("face", "article", "light", "long", "short"):
            z = [
                r
                for r in rs
                if r["kind"] == kind
                or (kind == "light" and r["kind"] in ("long", "short"))
            ]
            for et in ("horizon", "wider", "time", "idh"):
                sub = [
                    r
                    for r in z
                    if et == "time"
                    or r["end"] == et
                    or (et == "idh" and r["marker"] == "اذ")
                ]
                if not sub:
                    continue
                a = list(first(sub))
                which = [r for r in a if r["near"] and r["near"] != r["guess"]]
                wins = sum(r["hit"] for r in which)
                losses = sum(r["near_hit"] for r in which)
                items[".".join([name, kind, et])] = dict(
                    first=tally(a, "hit", alts),
                    all=dict(n=len(sub), right=sum(r["hit"] for r in sub)),
                    correct=Counter(r["sign"] for r in a if r["hit"]),
                    guesses=Counter(r["sign"] for r in a),
                    near=dict(
                        n=len(which),
                        wins=wins,
                        losses=losses,
                        p=sign_tail(wins, losses),
                    ),
                )
    return answers, both, dict(sites=items, pairs=info)
