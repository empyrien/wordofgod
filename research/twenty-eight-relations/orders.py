"""Search the source labels and runs, keeping distinct transcriptions and controls."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import chain
import sys
import re

from names import inputs, write, dump, panel
from words import afnan
from rectangle import witness, ABC, AXIS, NAME, STEPS, step, string
from amounts import FORMS
from directions import ALIASES, UP, DOWN, DOT, BACK

ARTICLE = re.compile(
    r"^(?:[وف]?[بك]?(?:ال)?|[وف]?لل?)(?:ايق[غع]|ابجد|اهطم|احست|افس[جح]|ابهش|ابتث|اجهز|اسب[عغ])(?:ي|يه|ية|يات|يين|يا|ا)?$"
)
HEAD = re.compile("ايق[غع]|ابجد|اهطم|احست|افس[جح]|ابهش|ابتث|اجهز|اسب[عغ]")
AXLETTERS = string(AXIS)
ALPHA = set(ABC)
ELEMENTS = ALIASES["elements"]
PLACES = ALIASES["places"]
TECH = {
    "quarter": re.compile("ارباع|چهارقسمت|چهارقسم|چارقسم"),
    "break": re.compile(
        r"^[وف]?(?:[بك]?(?:ال)?|لل?)?(?:تكسير|تكسيرات|تكسيرا|تكسيره|تكسيرها|تكسيرهم|مكسر|مكسره|مكسرة|مكسرا|تكسرها|تكسره|فكسرها|اكسرها)$"
    ),
    "lastword": re.compile(
        r"^(?:[وفب]?(?:ال|ل)?)?(?:مؤخر|موخر|مؤخرا|موخرا|مقدم|مقدما|مؤخره|موخره|مقدمه|واپسين)$"
    ),
    "reins": re.compile("^[وفبك]?(?:ال|لل?)?زمام(?:ا|ها|ه)?$"),
    "square": re.compile("تربيع|مربع|چهارگوش"),
    "analogues": re.compile("نظا(?:ئ|ي)ر"),
    "first": re.compile(
        "^(?:[وف]?(?:[بك]?(?:ال)?|لل?))(?:اول|اوله|اولها|اولين|اولي|نخست|نخستين|ابتدا|ابتداء)$"
    ),
    "last": re.compile("^(?:[وف]?(?:[بك]?(?:ال)?|لل?))(?:اخر|اخره|اخرها|اخرين|اخير|پايان|انتها)$"),
    "front": re.compile("^(?:[وفب]?(?:ال|ل)?)صدر(?:ه|ها)?$"),
    "rear": re.compile("^(?:[وفب]?(?:ال|ل)?)عجز(?:ه|ها)?$"),
    "row": re.compile("^[وف]?(?:[بك]?(?:ال)?|لل?)(?:سطر|السطرين|سطور|اسطر|سطرين|سطري|سطرها|سطره)$"),
    "question": re.compile("^[وف]?(?:[بك]?(?:ال)?|لل?)(?:سو?ال|س[ؤئ]وال|س[ؤئ]ال|پرسش|سواله)$"),
    "positions": re.compile("حرف|حروف|هجا|دا[يئ]ر|راست|جفر|بعدي|قبلي"),
    "element": re.compile("عناصر|عنصر|طبيعة|طبائع|طبايع|اركان"),
    "letters": re.compile("حرف|حروف|سمه|اسم|اسما|رسم|لفظ"),
    "number": re.compile("عدد|اعداد|هندس|رقم|حساب|ابجد|احسب|مراتب"),
    "points": DOT,
    "ascent": UP,
    "descent": DOWN,
    "return": BACK,
}


@lru_cache(50000)
def cues(t):
    return tuple(label for label, rx in TECH.items() if rx.search(t))


def features(w, i, j, radius=20):
    return " ".join(sorted({v for t in w[max(i - radius, 0) : j + radius + 1] for v in cues(t)}))


def match_rows(rows):
    lookup = defaultdict(list)
    for row, chars in rows.items():
        for direction, st in (("F", chars), ("R", chars[::-1])):
            for i in range(len(st) - 3):
                lookup[st[i : i + 4]].append((row, i, direction, st))
    return lookup


def subruns(stream, how, x, lookup):
    """Find maximal matches of >=4 letters, including single- and multi-token blocks."""
    if len(stream) < 4:
        return
    seq = "".join(z[1] for z in stream)
    for i in range(len(stream) - 3):
        for label, k, d, st in lookup.get(seq[i : i + 4], ()):
            if i and k and seq[i - 1] == st[k - 1]:
                continue
            length = 4
            while i + length < len(seq) and k + length < len(st) and seq[i + length] == st[k + length]:
                length += 1
            a, b = stream[i][0], stream[i + length - 1][0]
            if how == "groups" and length < 7:
                if all(len(x.w[s]) == 1 for s, _ in stream[i : i + length]):
                    continue
                if a == b and length != len(x.w[a]):
                    continue
            yield (
                panel(x),
                x.key,
                x.loc(a),
                x.loc(b),
                label,
                d,
                k + 1,
                length,
                seq[i : i + length],
                how,
                int(x.at[a][0] == x.at[b][0]),
                features(x.w, a, b),
            )


def gather_lists(x, lookup, isolated, seq_rows, counts):
    w = x.w

    def finish(mode, stream):
        if not stream:
            return
        if len(stream) >= 7 and mode == "isolated":
            counts["runs7"] += 1
            s = "".join(q[1] for q in stream)
            isolated.append(
                (panel(x), x.key, x.loc(stream[0][0]), x.loc(stream[-1][0]), len(s), len(set(s)), s)
            )
        seq_rows.extend(subruns(stream, mode, x, lookup))

    streams = {k: [] for k in ("isolated", "names", "particles", "groups")}
    for i, t in enumerate(w):
        letter = t if t in ALPHA else None
        if (
            not letter
            and t not in FORMS
            and t not in ("ثم", "حرف", "و", "ف")
            and not (
                2 <= len(t) <= 28
                and any(z in ALPHA for z in t)
                and len(set(t)) == len(t)
                and set(t) <= ALPHA
            )
        ):
            for mode, stream in streams.items():
                if stream:
                    finish(mode, stream)
                    stream.clear()
            continue
        spelled = FORMS[t][0] if t in FORMS else None
        for mode, s in streams.items():
            if mode == "particles" and t in ("و", "ثم", "حرف", "ف"):
                continue
            if mode == "isolated":
                val = letter
            elif mode == "names":
                val = letter or spelled
            elif mode == "particles":
                val = (
                    letter
                    or spelled
                    or (t[1] if len(t) == 2 and t[0] in "وف" and t[1] in ALPHA else None)
                )
            else:
                val = (
                    t
                    if (letter or 2 <= len(t) <= 28 and set(t) <= ALPHA and len(set(t)) == len(t))
                    else None
                )
            if val:
                s.extend((i, v) for v in val)
            elif s:
                finish(mode, s)
                s.clear()
    for mode, s in streams.items():
        finish(mode, s)


def chunk_windows(w, lex):
    """Every minimal contiguous span with >=3 distinct categories and width <=150."""
    hits = [(i, lex[t]) for i, t in enumerate(w) if t in lex]
    for t, (p, r) in enumerate(hits):
        seen = {r}
        for k in range(t + 1, len(hits)):
            j, val = hits[k]
            if j - p > 150:
                break
            if val == r:
                break
            if val in seen:
                continue
            seen.add(val)
            if len(seen) >= 3:
                yield hits[t : k + 1]
            if len(seen) == 4:
                break


def collect(data, arrangements):
    lookup = match_rows(arrangements)
    inc, labels, isolated, seq_rows, tech, near, blocks = [], [], [], [], [], [], []
    stats = defaultdict(Counter)
    held = {k: v for k, v in FORMS.items() if v[0] in AXLETTERS}
    axis = {k: str(AXLETTERS.index(v[0]) + 1) for k, v in held.items()}
    axis.update({z: str(i + 1) for i, z in enumerate(AXLETTERS)})
    cols = dict(elements=ELEMENTS, places=PLACES, axis=axis)
    tech_screen = re.compile(
        "تكسير|مكسر|سطر|زمام|نظا[ئي]ر|ارباع|چهارقسم|چارقسم|مقدم|م[وؤ]خر|صدر|مربع|تربيع|فكسرها|تكسرها|تكسره|اكسرها"
    )
    for x in data:
        w = x.w
        s = panel(x)
        d = stats[s]
        d["works"] += 1
        gather_lists(x, lookup, isolated, seq_rows, d)
        for i, t in enumerate(w):
            if ("ا" in t or "ي" in t) and (m := HEAD.search(t)):
                exact = bool(ARTICLE.fullmatch(t))
                inc.append((s, x.key, x.loc(i), t, m[0], int(exact), features(w, i, i, 25)))
                d["incipit_" + m[0]] += exact
            if not tech_screen.search(t):
                continue
            mode = set(cues(t))
            shown = set(mode) & {"quarter", "break", "reins"}
            context = features(w, i, i, 8)
            if "analogues" in mode and re.search("number|letters|positions|square|break", context):
                shown.add("analogues")
            if "row" in mode and re.search("square|question|first|last|quarter", context):
                shown.add("row")
            if "front" in mode and re.search("lastword|rear", context):
                shown.add("front")
            if "lastword" in mode:
                other = "مقدم" if "مقدم" not in t else "م[وؤ]خر"
                if re.search(other, " ".join(w[max(0, i - 8) : i + 9])) or "front" in context:
                    shown.add("lastword")
            if "square" in mode and re.search("row|break|positions|element|number", context):
                shown.add("square")
            if shown:
                tech.append((s, x.key, x.loc(i), t, " ".join(sorted(shown)), features(w, i, i)))
        for label, lex in cols.items():
            for h in chunk_windows(w, lex):
                i = h[0][0]
                j = h[-1][0]
                seq = "".join(e[1] for e in h)
                tot = len(set(seq))
                d[f"{label}_{tot}"] += 1
                linked = {
                    k: [
                        (a, lk[w[a]]) for a in range(max(0, i - 20), min(len(w), j + 21)) if w[a] in lk
                    ]
                    for k, lk in cols.items()
                    if k != label
                }
                coords = {k: "".join(v for _, v in positions) for k, positions in linked.items()}
                joint = max(len(set(v)) for v in coords.values())
                if s not in ("BB", "BH", "BRL", "QA") and joint < 2 and tot < 4:
                    continue
                locs = [p for p, _ in h]
                blocks.append(
                    (
                        s,
                        x.key,
                        label,
                        tot,
                        x.refs(locs),
                        seq,
                        " ".join(w[p] for p in locs),
                        j - i,
                        int(x.at[i][0] == x.at[j][0]),
                        *(coords.get(k, "") for k in cols),
                        features(w, i, j, 20),
                    )
                )
                if joint >= 3:
                    near.append(
                        (
                            s,
                            x.key,
                            label,
                            tot,
                            x.refs(locs),
                            seq,
                            *(coords.get(k, "") for k in cols),
                            features(w, i, j),
                        )
                    )
        for i, t in enumerate(w):
            if t not in axis:
                continue
            for j in range(max(0, i - 6), min(len(w), i + 7)):
                if w[j] in ELEMENTS:
                    labels.append(
                        (
                            s,
                            x.key,
                            x.loc(i),
                            x.loc(j),
                            t,
                            axis[t],
                            w[j],
                            ELEMENTS[w[j]],
                            j - i,
                            int(x.at[i][0] == x.at[j][0]),
                            features(w, i, j),
                        )
                    )
    write("incipits.csv", "panel id at token key marked cues", inc)
    write(
        "lists.csv.gz",
        "panel id start end heading direction offset n letters mode single_paragraph cues",
        seq_rows,
    )
    write("isolated.csv", "panel id start end n distinct letters", isolated)
    write("techniques.csv", "panel id at token type cues", tech)
    write(
        "assignments.csv", "panel id at near letter rank element class gap same_paragraph cues", labels
    )
    write(
        "ordered-ranks.csv",
        "panel id class n positions order text span same_paragraph elements places axis cues",
        blocks,
    )
    write("together.csv", "panel id class n positions order elements places axis cues", near)
    dump("orders.json", dict(counts=stats, lists=len(seq_rows)))


def main(args):
    rows = witness(args[4])
    sheets = {n: r for n, r in zip(NAME, rows)}
    for k, p in STEPS.items():
        if string(step(p)) != rows[k]:
            sheets[NAME[k] + "*"] = string(step(p))
    # The second pair of orders was added after seven-orders-plan.
    for skip in (2, 14):
        full = string(step(skip))
        sheets[full[:4]] = full
    sheets["axis"] = AXLETTERS
    assert ABC == rows[1]
    collect(chain(inputs(args[:-1]), afnan(args[-1])), sheets)


if __name__ == "__main__":
    main(sys.argv[1:])
