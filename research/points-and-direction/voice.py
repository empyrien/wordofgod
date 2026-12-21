"""Temporal clauses, life/death antimetabole, and their continuations."""

from collections import Counter, defaultdict
from itertools import chain
import sys

from directions import DOT, UP
from origin import point_trios
from sources import save, table, works, scripture, pack
from historical import older

COMPOUND = {"كلشيء", "كلشي", "كلشئ", "كلشئء"}
FORMS = {
    p + v: (tag, act, int(v == "حي"))
    for p, tag in (("ي", "he"), ("ت", "you"), ("ن", "we"))
    for v, act in (("حيي", "L"), ("حي", "L"), ("ميت", "D"))
}
for a in ("", "ال"):
    for v, k in (("محيي", "L"), ("محي", "L"), ("مميت", "D")):
        FORMS[a + v] = ("name", k, int(v == "محي"))
TARGET = "حي لا يموت في قبضته ملكوت كل شيء".split()
ALT = "تبعث من في القبور وانك لعلي كل شيء قدير".split()


def head(t):
    return t[1:] if t.startswith("و") and len(t) > 2 else t


def follow(w, p, allow_thumma=True):
    """Return position, conjunction and bare second form."""
    if p + 1 == len(w):
        return None
    t = w[p + 1]
    if t == "و" or allow_thumma and t == "ثم":
        if p + 2 < len(w):
            return p + 2, t, w[p + 2]
    elif t.startswith("و") and len(t) > 2:
        return p + 1, "و", t[1:]
    return None


def openings(w):
    for i, t in enumerate(w):
        if t in ("من", "ومن", "فمن") and i + 2 < len(w) and w[i + 1] in ("قبل", "بعد"):
            other = "بعد" if w[i + 1] == "قبل" else "قبل"
            result = follow(w, i + 1, False)
            if result:
                j, _, u = result
                way = "time" if other == "بعد" else "time_back"
                if u == "من" and w[j + 1 : j + 2] == [other]:
                    yield i, j + 1, way
                if u == other:
                    yield i, j, way + "_short"
        if t in ("قبل", "وقبل", "فقبل", "بعد", "وبعد", "فبعد"):
            order = "before" if t.endswith("قبل") else "after"
            result = follow(w, i, False)
            if result and result[2] == ("بعد" if order == "before" else "قبل"):
                yield i, result[0], order
        if t in ("الخلق", "والخلق", "فالخلق", "الامر", "والامر", "فالامر"):
            front = t.endswith("الخلق")
            result = follow(w, i, False)
            if result and result[2] == ("الامر" if front else "الخلق"):
                yield i, result[0], "creation" if front else "command"


def phrases(w):
    sites = list(openings(w))
    times = {i: b for i, b, k in sites if k == "time"}
    for i, j, k in sites:
        yield i, j, k
        if k in ("creation", "command"):
            has_lahu = i and w[i - 1] in ("له", "وله", "فله")
            if has_lahu:
                yield i - 1, j, "lahu_" + k
            if j + 1 in times:
                yield i, times[j + 1], k + "_time"
                if has_lahu:
                    yield i - 1, times[j + 1], "lahu_" + k + "_time"


def utterances(w):
    for i, t in enumerate(w):
        if len(t) > 7 or len(t) < 3 or t[-1] not in "يت":
            continue
        f = FORMS.get(head(t))
        if not f:
            continue
        tag, a, short = f
        ps, seq, joins = [i], a, []
        while len(ps) < 4:
            nxt = follow(w, ps[-1])
            if not nxt or nxt[2] not in FORMS:
                break
            j, con, word = nxt
            person, b, s = FORMS[word]
            if tag != person:
                break
            ps.append(j)
            seq += b
            short += s
            joins.append(con)
        if len(ps) >= 2 and a != seq[1]:
            yield ps, seq, joins, tag, short


def patterns(w):
    """All three ways to repeat two words twice, consecutive waw links."""
    for i, t in enumerate(w):
        if len(t) < 3:
            continue
        p = i
        ts = []
        js = [i]
        for _ in range(3):
            part = follow(w, p, False)
            if not part or len(part[2]) < 3:
                break
            p, _, z = part
            js.append(p)
            ts.append(z)
        if len(ts) != 3:
            continue
        for first in {t, head(t)}:
            if len(first) < 3:
                continue
            tokens = [first, *ts]
            if len(set(tokens)) == 2 and tokens.count(first) == 2:
                order = "".join("A" if z == first else "B" for z in tokens)
                yield js, tokens, order


def compressed(s):
    out = []
    for word in s:
        if word in ("و", "ف"):
            continue
        base = word[1:] if word.startswith("و") and len(word) > 2 else word
        if base in COMPOUND:
            out.extend(["كل", "شيء"])
        else:
            out.append("شيء" if base in ("شيء", "شئ", "شي") else base)
    return out


def content(w, i):
    scope = w[i + 1 : i + 13]
    s = compressed(scope)

    # No reading past the 12 raw-token window even if split conjunctions
    # occupy some of it. Report both the components and their order.
    def at(pattern):
        for j in range(len(s) - len(pattern) + 1):
            if all(u == t or isinstance(t, tuple) and u in t for u, t in zip(s[j:], pattern)):
                return j + 1
        return 0

    h = at(["حي", "لا", ("يموت", "تموت", "نموت")])
    m = at(["في", ("قبضته", "قبضتك", "قبضتنا"), "ملكوت", "كل", "شيء"])
    g = at([("تبعث", "يبعث", "نبعث"), "من", "في", "القبور"])
    q = at(["كل", "شيء", "قدير"])
    return [h, m, g, q, int(0 < h < m), int(0 < g < q), at(TARGET), at(compressed(ALT))]


def gather(x, rows, counts):
    w = x.w
    sites = list(phrases(w))
    pairs = list(utterances(w))
    sides = {ps[0]: (ps, seq, joins, p, sh) for ps, seq, joins, p, sh in pairs}
    times = [(i, j) for i, j, k in sites if k == "time"]
    ends = {j + 1 for _, j in times}
    exact = {j + 1 for i, j, k in sites if k == "lahu_creation_time"}
    for i, j, k in sites:
        start = j + 1
        first = w[start] if start < len(w) else ""
        if first == "و" and start + 1 < len(w):
            start += 1
        p, s, g, f, h = sides.get(start, ([], "", [], "", ""))
        rows["temporal"].append(
            [
                x.key,
                k,
                x.loc(i),
                x.loc(j),
                first,
                f,
                s,
                "".join(g),
                h,
                int(j + 1 in exact),
                int(start != j + 1),
            ]
        )
    for ps, s, g, k, sh in pairs:
        a = ps[0]
        before = [a - j - 1 for i, j in times if 0 < a - j <= 21]
        after = [i - ps[1] - 1 for i, j in times if 0 < i - ps[1] <= 21]
        rows["life"].append(
            [
                x.key,
                k,
                s,
                x.refs(ps),
                "".join(g),
                sh,
                int(a in ends),
                int(a in exact),
                min(before, default=""),
                min(after, default=""),
                *content(w, ps[-1] if s in ("LDDL", "DLLD") else ps[1]),
            ]
        )
    gen = list(patterns(w))
    if gen:
        dots = [j for j, t in enumerate(w) if ("نقط" in t or "نقاط" in t) and DOT.fullmatch(t)]
        ups = [j for j, t in enumerate(w) if UP.search(t)]
        trios = set(p for p, *_ in point_trios(w))
        for ps, terms, order in gen:
            a = ps[0]

            def near(cues):
                return min((a - p for p in cues if 0 < a - p <= 100), default="")

            tag = "life" if all(t in FORMS for t in terms) else "other"
            rows["mirrors"].append(
                [
                    x.key,
                    tag,
                    order,
                    x.refs(ps),
                    " ".join(terms),
                    int(a in ends),
                    near([p for _, p in times]),
                    near(dots),
                    near(ups),
                    near(trios),
                ]
            )
    key = x.key[:4] if x.author == "ET" else x.author
    counts[key]["words"] += len(w)
    counts[key]["records_or_volumes"] += 1


def all_works(collection, extra, simple, early):
    return chain(
        works(collection, extra),
        (pack("Q." + r, [(1, " ".join(s))]) for r, s in scripture(simple)),
        older(early),
    )


def main(collection, extra, simple, early):
    rows = defaultdict(list)
    counts = defaultdict(Counter)
    for x in all_works(collection, extra, simple, early):
        gather(x, rows, counts)
    table(
        "temporal.csv",
        "id kind start end next person acts connectors short long_context detached",
        rows["temporal"],
    )
    table(
        "life.csv",
        "id person acts positions connectors short immediate long_context before after living hand graves powerful living_hand graves_powerful literal_he literal_you",
        rows["life"],
    )
    table(
        "mirrors.csv",
        "id kind order positions terms immediate before point ascent cluster",
        rows["mirrors"],
    )
    save("voice.json", dict(counts))
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
