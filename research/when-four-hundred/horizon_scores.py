"""No adjustment of a forecast to a revealed target, including prefixes."""

from collections import Counter
from dots import first
from horizon import N, ALT, V
from measure import total, number
from score import sign_tail
from parallel import insertion


def letter_form(w):
    for s in (*ALT, V["-"]):
        if w in (s, s + "ت"):
            return s
    return ""


def answer(r, x):
    tag = {k: r[k] for k in ("id", "at", "where", "layout", "kind")}
    double = r["kind"] == "pair"
    verb = x.split()[0]
    sign = r["sign"]
    noun = N[sign] if double else r["subject"]
    extra = " " + noun if double else ""
    stem = letter_form(verb)

    def expected(base):
        return base + ("ت" if sign == "+" else "") + extra

    def fixed(s):
        return V[s] + (" " + N[s] if double else "")

    return (
        tag
        | dict(
            actual=x,
            hit=int(x == r["guess"]),
            verb_hit=int(verb == V[sign]),
            ordinary_hit=int(x == r["ordinary"]),
            plus=int(x == fixed("+")),
            minus=int(x == fixed("-")),
            noun_hit=int(double and noun == x.split()[1]),
            stem=stem if not double else "",
            gram=int(bool(stem) and x == expected(stem) and not double),
            sun=int(
                bool(stem)
                and not double
                and x == stem + ("ت" if total(noun) == 400 else "")
            ),
        )
        | {s: int(x == expected(s)) for s in ALT}
    )


def tally(rs, field="hit", alternatives=("ordinary_hit", "plus", "minus", *ALT)):
    ans = dict(
        n=len(rs),
        works=len({r["id"] for r in rs}),
        right=sum(r[field] for r in rs),
        contexts=len({r["masked"] for r in rs if r[field]}),
    )
    for cmp in alternatives:
        cnt = Counter((r[field], r[cmp]) for r in rs)
        a, b = cnt[1, 0], cnt[0, 1]
        ans[cmp] = dict(right=cnt[1, 1] + b, win=a, loss=b, p=sign_tail(a, b))
    return ans


def summary(rows):
    z = list(first(rows))
    o = dict(
        first=tally(z),
        all=tally(rows),
        by_sign={
            s: tally(list(first([r for r in rows if r["sign"] == s]))) for s in "+-"
        },
        verbs=sum(r["verb_hit"] for r in z),
        nouns=sum(r["noun_hit"] for r in z),
    )
    stemmed = list(first([r for r in rows if r["stem"]]))
    for r in stemmed:
        r["same_plus"] = int(r["actual"].endswith("ت"))
        r["same_minus"] = 1 - r["same_plus"]
    o["conditional"] = tally(stemmed, "gram", ("same_plus", "same_minus", "sun"))
    return o


def comparison(rows):
    others = {(r["id"], r["subject"]): r for r in rows if r["kind"] == "outside"}
    common = []
    for r in rows:
        k = (r["id"], r["subject"])
        if r["layout"] == "direct" and not r["kind"] == "pair" and k in others:
            common.append(r | dict(no=others[k]["hit"]))
    return dict(
        per_noun=tally(list(first(common, ("subject",))), "hit", ("no",)),
        per_work=tally(list(first(common)), "hit", ("no",)),
    )


def select(rows):
    for k in (
        "strict",
        "added",
        "base",
        "exposed",
        "all",
        "other_position",
        "base_other",
        "new_paragraph",
    ):
        if k == "strict":
            seq = [r for r in rows if r["strict"]]
        elif k == "base":
            seq = [r for r in rows if r["group"] in ("recorded", "unlisted")]
        elif k == "base_other":
            seq = [
                r
                for r in rows
                if not r["oldlight"] and r["group"] in ("recorded", "unlisted")
            ]
        elif k == "other_position":
            seq = [r for r in rows if not r["oldlight"]]
        elif k == "new_paragraph":
            seq = [r for r in rows if not r["prior"]]
        elif k == "all":
            seq = rows
        else:
            seq = [r for r in rows if r["group"] == k]
        yield k, seq


def double(pair, idx):
    k = pair["id"]
    d = pair["arm"] in ("pair", "familiar")
    u, v = [
        idx[k, pair[name], pair[name + "_subject"], d] for name in ("first", "second")
    ]
    a, b = (r["actual"].split()[0] for r in (u, v))
    delta = number(a, b)
    signed = int(delta == 400 * (1 if pair["sign"] == "+" else -1))
    same = int(u["verb_hit"] and v["verb_hit"])
    change = a + "ت" == b if pair["sign"] == "+" else b + "ت" == a
    return (
        {k: pair[k] for k in ("id", "arm", "first", "second")}
        | dict(
            masked=u["masked"] + " " + v["masked"],
            actual=u["actual"] + " | " + v["actual"],
            verbs=same,
            delta=delta,
            signed=signed,
            final_t=int(change),
            other=int(signed and not (insertion(a, b) or insertion(b, a))),
        )
        | {
            s: int(u[s] and v[s])
            for s in ("hit", "ordinary_hit", "plus", "minus", *ALT)
        }
    )


def score(tab, pairs, ans):
    single = [answer(r, ans[r["id"], r["layout"], r["kind"], r["at"]]) for r in tab]
    data = [r | s for r, s in zip(tab, single, strict=True)]
    idx = {(r["id"], r["at"], r["where"], r["kind"] == "pair"): r for r in data}
    assert len(idx) == len(data)
    both = [double(p, idx) for p in pairs]
    joined = [r | s for r, s in zip(pairs, both, strict=True)]
    out = {"controls": {}, "sites": {}, "pairs": {}}
    for panel, group in select(data):
        if panel in ("base", "exposed", "all", "added"):
            out["controls"][panel] = comparison(group)
        for layout in ("direct", "inverted"):
            h = [r for r in group if r["layout"] == layout]
            for kind in ("pair", "familiar", "core", "extended"):
                rows = [
                    r
                    for r in h
                    if r["kind"] == kind
                    or (kind == "familiar" and r["kind"] == "pair" and r["familiar"])
                ]
                out["sites"][".".join([panel, layout, kind])] = summary(rows)
    for panel, group in select(joined):
        for arm in ("pair", "familiar", "core", "extended", "any"):
            rows = [r for r in group if r["arm"] == arm]
            out["pairs"][panel + "." + arm] = dict(
                metric=tally(rows),
                signs=Counter(r["sign"] for r in rows),
                **{
                    k: sum(r[k] for r in rows)
                    for k in ("verbs", "signed", "final_t", "other")
                },
            )
    return out, single, both
