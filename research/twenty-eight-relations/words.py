"""Word order as singulars, duals or plurals. No theological or morphological tags inferred."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import groupby
import sys

from names import inputs, write, dump, HERE, panel
from lines import forms, screen
from sources import pack, inv

sys.path.insert(0, str(HERE.parent / "forty-two-verses"))
import qa_parse  # noqa: E402

NOUN = {}
for name, groups in (
    ("secret", ["سر سرا", "سرين سران", "اسرار اسرارا"]),
    ("line", ["سطر سطرا", "سطرين سطران", "اسطر سطور اسطرا سطورا"]),
):
    for n, group in enumerate(groups, 1):
        for t in group.split():
            for w, definite in forms(t):
                NOUN[w] = (name, n, definite)
SQUARE = {
    w
    for t in "مربع مربعا مربعه مربعة تربيع تربيعا رباعي رباعيا رباعيه چهارگوش چهارگوشه".split()
    for w, _ in forms(t)
}
ENDPOINT = {
    w: s
    for s, opts in (
        ("first", "اول اولی اولين اولان اولان اولتين اولتان اوائل اوايل اولها اوله نخستين اولي"),
        ("last", "اخر اخرين اخران اخرهما اخري اخرتين اخير اخيرين اخيران اخيره اخرها اخره آخرين نهايت"),
    )
    for t in opts.split()
    for w, _ in forms(inv.normalize(t))
}
ENDS = {
    w: n
    for n, t in enumerate(("اولين اولان اولتين اولتان", "اخرين اخران اخيرين اخيران اخرتين اخرتان"))
    for a in t.split()
    for w, article in forms(a)
    if article
}


def afnan(chapters):
    qa_parse.SRC = Path(chapters)
    for ch in qa_parse.load():
        marks, _ = qa_parse.segments(ch)
        yield pack(
            "QA%03d" % ch["n"],
            ((f"{n}p{v['page']}", inv.normalize(v["text"])) for n, v in enumerate(marks, 1)),
        )


def pi_parts(x):
    """Heading excluded when adjacent. Keep absolute paragraph numbers."""
    if x.key != "BB00002":
        return []
    marks = [p for p in range(len(x.w) - 3) if x.at[p][1] == 1 and x.w[p : p + 2] == ["بسم", "الله"]]
    assert len(marks) == 111
    ends = [i for i in range(len(x.w)) if x.at[i][1] == 1 and x.w[i] in ("سورة", "سوره")]
    out = []
    for n, i in enumerate(marks, 1):
        h = marks[n] if n < len(marks) else len(x.w)
        j = next((u for u in ends if i < u < h), h)
        out.append((f"PI{n:03}", i, j))
    return out


def short_pairs(words, Idx):
    for k, i in enumerate(Idx):
        a, na, da = NOUN[words[i]]
        for j in Idx[k + 1 :]:
            if j - i > 11:
                break
            b, nb, db = NOUN[words[j]]
            if a != b:
                yield i, j, a, b, na, nb, da, db


def boundary(arcs, left, right):
    """Both nouns must be inside their band's first or last fifth."""
    length = right - left
    first = [z for z in arcs if z[0] >= left and (z[1] - left + 1) * 5 <= length]
    last = [z for z in arcs if z[1] < right and (right - z[0]) * 5 <= length]
    for begin in first:
        for end in last:
            if begin[2] == end[3]:
                yield begin, end


def codes(x, p, q):
    """Annotate connectors, including joined prepositions as written."""
    word = x.w[q]
    prefix = word[1:] if word.startswith(("و", "ف")) else word
    if q == p + 1:
        return "b" if prefix.startswith("ب") else "adjacent"
    if q == p + 2 and x.w[p + 1] in ("في", "من", "علي", "ب", "بين", "فوق", "عن", "تحت"):
        return x.w[p + 1]
    return "+" + str(q - p - 1)


def data_rows(items, transcript):
    rows, edges, ends, squares, first_last, qa_duals = [], [], [], [], [], []
    count = defaultdict(Counter)
    veil, long_short = [], {}

    def record(x, kind, unit, a, b, arcs):
        for opener, ending in boundary(arcs, a, b):
            # Same number means both positions in one pairing have the same
            # grammatical number as their counterparts in the other pairing.
            rows_ = (
                x.key,
                kind,
                unit,
                b - a,
                x.refs(opener[:2]),
                x.refs(ending[:2]),
                opener[2],
                "".join(map(str, opener[4:6])),
                "".join(map(str, ending[4:6])),
                int(opener[4:6] == ending[4:6][::-1]),
                codes(x, *opener[:2]),
                codes(x, *ending[:2]),
                int(opener[6:8] == ending[6:8][::-1]),
            )
            edges.append(rows_)

    for source in (items, afnan(transcript)):
        for x in source:
            w = x.w
            s = panel(x)
            d = count[s]
            d["works"] += 1
            if s in ("QA", "BB", "BH"):
                for i in range(len(w) - 1):
                    if w[i] in ("الستر", "السطر") and w[i + 1] == "المربع":
                        veil.append(
                            (s, x.key, x.loc(i), w[i], w[i + 1], int(x.at[i][0] == x.at[i + 1][0]))
                        )
                if x.key in ("BB00002", "QA088"):
                    target = "2177" if s == "BB" else "22p178"
                    para = [t for t, z in zip(w, x.at) if str(z[0]) == target]
                    marks = [j + 1 for j, t in enumerate(para) if t == "الاكبر"]
                    assert para[13:15] == ["الخط", "الاكبر"]
                    e = 45 if s == "BB" else 14
                    assert (
                        para[e] == "الاكبر"
                        and "".join(para[e + 1 : e + 1 + (3 if s == "BB" else 4)]) == "الاوقدغفرنا"
                    )
                    long_short[s] = {
                        "id": x.key,
                        "unit": target,
                        "first_locus": 15,
                        "resumes_after": e + 1,
                        "repeated_ending_positions": marks,
                        "words_between_including_second": e - 14,
                        "length": len(para),
                        "prefix_until_first_end": para[:15],
                    }
            toks = [i for i, t in enumerate(w) if t in NOUN]
            arcs = list(short_pairs(w, toks))
            for i in toks:
                role, num, article = NOUN[w[i]]
                d[role + "_n" + str(num)] += 1
                if s == "QA" and num == 2:
                    qa_duals.append((x.key, x.loc(i), role, w[i], int(article)))
                if role == "line":
                    for j in range(max(i - 3, 0), min(len(w), i + 4)):
                        if w[j] in SQUARE:
                            squares.append(
                                (s, x.key, x.loc(i), x.loc(j), w[i], w[j], j - i, screen(i, w))
                            )
                if s not in ("BB", "BH", "QA"):
                    continue
                for j in range(max(i - 11, 0), min(len(w), i + 12)):
                    if w[j] in ENDPOINT:
                        ends.append(
                            (
                                s,
                                x.key,
                                x.loc(i),
                                role,
                                w[i],
                                x.loc(j),
                                w[j],
                                j - i,
                                ENDPOINT[w[j]],
                                int(x.at[i][0] == x.at[j][0]),
                            )
                        )
            if s in ("BB", "BH", "QA"):
                pairs = [i for i, t in enumerate(w) if t in ENDS]
                for n, i in enumerate(pairs):
                    for j in pairs[n + 1 :]:
                        if j - i > 150:
                            break
                        if ENDS[w[i]] != ENDS[w[j]]:
                            first_last.append(
                                (
                                    s,
                                    x.key,
                                    x.loc(i),
                                    x.loc(j),
                                    w[i],
                                    w[j],
                                    j - i,
                                    int(x.at[i][0] == x.at[j][0]),
                                    " ".join(x.loc(t) for t in toks if i - 10 <= t <= j + 10),
                                )
                            )
            if not arcs:
                continue
            d["work_with_both"] += 1
            if len({arr[2] for arr in arcs}) == 2:
                d["both_directions"] += 1
            for i, j, a, b, na, nb, da, db in arcs:
                p = codes(x, i, j)
                d[a + "_first"] += 1
                if p == "في":
                    d[a + "_fi_" + b] += 1
                rows.append(
                    (
                        s,
                        x.key,
                        x.loc(i),
                        x.loc(j),
                        j - i,
                        a,
                        b,
                        w[i],
                        w[j],
                        na,
                        nb,
                        int(da),
                        int(db),
                        p,
                        int(x.at[i][0] == x.at[j][0]),
                    )
                )
            if s in ("QA", "BB", "BH"):
                record(x, "work", x.key, 0, len(w), arcs)
                for pid, a, b in pi_parts(x):
                    record(x, "chapter", pid, a, b, arcs)
                paras = {x.at[z[0]][0] for z in arcs if x.at[z[0]][0] == x.at[z[1]][0]}
                if s != "QA":
                    for pid, g in groupby(range(len(w)), key=lambda n: x.at[n][0]):
                        if pid in paras:
                            vals = list(g)
                            record(x, "paragraph", str(pid), vals[0], vals[-1] + 1, arcs)
    write(
        "order-forms.csv",
        "panel id first second gap first_role second_role x y n1 n2 article1 article2 connector same_paragraph",
        rows,
    )
    write(
        "edge-pairs.csv",
        "id scale unit words opening close first_role open_numbers close_numbers same_number_by_noun open_link close_link same_article_by_noun",
        edges,
    )
    write("qa-duals.csv", "chapter segment_page_position role form article", qa_duals)
    write("square-lines.csv", "panel id line square noun descriptor gap cues150", squares)
    write("ends-forms.csv", "panel id at role form end_at end gap kind same_paragraph", ends)
    write(
        "two-ends.csv",
        "panel id first second a b gap same_paragraph nearby_secret_or_line",
        first_last,
    )
    assert long_short["BB"]["prefix_until_first_end"] == long_short["QA"]["prefix_until_first_end"]
    for r in long_short.values():
        del r["prefix_until_first_end"]
    write("veil.csv", "panel id at noun descriptor within", veil)
    dump("veil.json", long_short)
    dump("words.json", dict(count=count, edges=len(edges)))


if __name__ == "__main__":
    data_rows(inputs(sys.argv[1:-1]), sys.argv[-1])
