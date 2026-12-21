"""Locate letter explanations across complete records. Search the actual unaltered PI reading."""

from pathlib import Path
from collections import Counter, defaultdict, deque
from itertools import permutations
from functools import lru_cache
import re
import sys

HERE = Path(__file__).resolve().parent
for d in ("all-records", "land-and-lord"):
    sys.path.insert(0, str(HERE.parent / d))
from inclusion import GROUPS, readings, write  # noqa: E402
from turns import normalized, location, save  # noqa: E402
from passages import raw_rows, value  # noqa: E402

ALPHA = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
NAMES = {
    "A": "الف",
    "B": "باء با",
    "D": "دال",
    "H": "حاء حا",
    "Y": "ياء يا",
    "M": "ميم",
    "E": "هاء ها",
}
LETS = {"ا": "A", "ب": "B", "د": "D", "ح": "H", "ي": "Y", "م": "M", "ه": "E"}
NOUN = {}
for tag, forms in NAMES.items():
    for form in forms.split():
        for conj in ("", "و", "ف"):
            for art in ("", "ال", "بال", "لال", "كال", "لل"):
                for end in ("", "ا", "ي", "ين"):
                    if len(form) == 2 and end:
                        continue
                    NOUN[conj + art + form + end] = tag
# Do not call the Persian preposition ba or the vocative ya an unambiguous letter name.
WEAK = {"با", "وبا", "فبا", "يا", "ويا", "فيا", "ها", "وها", "فها", "حا", "وحا", "فحا"}
CUES = {
    "R": re.compile("تكر[اي]|تكرر|مكرر|كررت|ضعف|ضاعف|تثني|مرتين|دوبار|دوبرابر"),
    "5": re.compile("^[وف]?(?:ال|ب|بال|لل)?(?:خمس[هة]?|پنج|5)$"),
    "O": re.compile("وسط|توس[ط]|ميان|بينهما|بينها|منتصف"),
    "G": re.compile("يمين|ايمن|راست"),
    "L": re.compile("يسار|شمال|ايسر|چپ"),
    "T": re.compile("عرش|عرشي"),
    "P": re.compile("حمد"),
    "8": re.compile("ثمان|هشت|^8$"),
    "W": re.compile("واحد"),
    "S": re.compile(
        "هيكل|هياكل|جدول|سطور|سطر|اشكال|تماثيل|طلسم|شكل|قيدور|صميد|قصيم|مرعي"
    ),
}
SAMPLES = {
    "four": "ABDH",
    "PI": "AYDH",
    "name": "HMD",
    "relation": "HMDR",
    "five": "HR5M",
    "order": "HDGL",
    "centre": "HDGLO",
    "bearers": "HDTR",
    "all": "ABDHMR",
    "table": "HDMSR",
}
SHORT = {
    "ا": "A",
    "الف": "A",
    "واحد": "A",
    "يك": "A",
    "يكي": "A",
    "ب": "B",
    "اثنين": "B",
    "اثنان": "B",
    "دو": "B",
    "د": "D",
    "اربعة": "D",
    "اربعه": "D",
    "اربع": "D",
    "چهار": "D",
    "ح": "H",
    "ثمانية": "H",
    "ثمانيه": "H",
    "ثمان": "H",
    "هشت": "H",
}
EXPRESSIONS = {
    "repeatD": "الحاء تكرار الدال",
    "repeatB": "الدال تكرار الباء",
    "repeatA": "الباء تكرار الالف",
    "repeatY": "الدال تكرار الياء",
    "fromY": "الياء تكرار الالف",
    "D_to_H": "تكرار الدال الحاء",
    "B_to_D": "تكرار الباء الدال",
    "times5": "تكرار الحاء خمس مرات",
    "centre": "فتوسطت لان لها الجامعية",
    "right": "عن يمينها الحاء",
    "left": "عن يسارها الدال",
    "praise": "فاشتق الحمد",
    "temple": "حملة العرش وسكنة الفرش",
}
START = defaultdict(list)
for key, expr in EXPRESSIONS.items():
    tokens = expr.split()
    for prefix in ("", "و", "ف"):
        START[prefix + tokens[0]].append((key, tokens))


@lru_cache(maxsize=250000)
def tags(w):
    result = "".join(e for e, rx in CUES.items() if rx.search(w))
    return NOUN.get(w, "") + result


def units(base, school):
    yield from raw_rows(base, school)
    for k, _, rows in readings(base, sample="omitted"):
        yield k, rows


def windows(events, want, max_width=300):
    """All inclusion-minimal intervals by endpoints. Clipping by width is symmetric."""
    required = set(want)
    q = deque()
    freq = Counter()
    for j, g in events:
        codes = set(g) & required
        if not codes:
            continue
        q.append((j, codes))
        freq.update(codes)
        while q and (j - q[0][0] >= max_width or all(freq[m] > 1 for m in q[0][1])):
            freq.subtract(q.popleft()[1])
        if q and all(freq[t] for t in required):
            yield q[0][0], j
            freq.subtract(q.popleft()[1])


def positions(k, w, at, a, b):
    return {**location(k, at, a, b), "family": GROUPS[k]["main"] if k in GROUPS else k}


def compact(w):
    """The same list, without paragraph boundaries, with detached w/f treated as clitics."""
    return [
        (i, word[1:] if len(word) > 1 and word.startswith(("و", "ف")) else word)
        for i, word in enumerate(w)
        if word not in ("و", "ف")
    ]


def chain(k, w, at):
    if not any("تكرار" in t for t in w):
        return
    stream = compact(w)
    z = [t for _, t in stream]
    for j in range(0, len(z) - 8):
        if z[j + 1 : j + 9 : 3] == ["تكرار"] * 3:
            a, b = stream[j][0], stream[j + 8][0]
            yield {
                **positions(k, w, at, a, b),
                "terms": " ".join(z[j : j + 9]),
                "pivots_equal": int(z[j + 2] == z[j + 3] and z[j + 5] == z[j + 6]),
            }


def condense(w):
    # Whole-token and exact letter forms, in both directions. Ignore free w/f, allow attached conjunction.
    for mode in ("digit", "letter", "name", "short", "word"):
        emitted = []
        for i, t in enumerate(w):
            if t in ("و", "ف"):
                continue
            z = t[1:] if t[:1] in ("و", "ف") and len(t) > 1 and t != "واحد" else t
            if mode == "digit":
                v = {"1": "A", "2": "B", "4": "D", "8": "H"}.get(z, "")
            elif mode == "letter":
                v = LETS.get(z, "")
            elif mode in ("name", "short"):
                v = NOUN.get(t, "") if mode == "short" or t not in WEAK else ""
            else:
                v = (
                    SHORT.get(z, z in ("الاحد", "احد") and "A" or "")
                    if len(z) > 1
                    else ""
                )
            if not v:
                emitted.clear()
                continue
            emitted.append((i, v))
            if len(emitted) > 4:
                emitted.pop(0)
            if len(emitted) == 4:
                code = "".join(c for _, c in emitted)
                if code in ("ABDH", "HDBA", "AYDH", "HDYA"):
                    yield emitted[0][0], i, mode, code


def examine(k, rows, hits, phrases, seq, pairs, context, levels, chains):
    w, at = [], []
    for p, s in rows:
        ts = normalized(s).split()
        w.extend(ts)
        at.extend((p, j + 1) for j in range(len(ts)))
    chains.extend(chain(k, w, at))
    cols = levels[k[:2]]
    cols.update(records=1, tokens=len(w))
    for a, b, mode, code in condense(w):
        seq.append(
            {
                **positions(k, w, at, a, b),
                "mode": mode,
                "sequence": code,
                "words": " ".join(w[a : b + 1]),
            }
        )
    events = [(j, tags(v)) for j, v in enumerate(w) if tags(v)]
    for i, v in enumerate(w):
        if v in ("1248", "8421"):
            seq.append(
                {
                    **positions(k, w, at, i, i),
                    "mode": "number",
                    "sequence": v,
                    "words": v,
                }
            )
        if v in ("ابدح", "حدبا", "ايدح", "حديا", "ابدحم", "محدبا"):
            seq.append(
                {
                    **positions(k, w, at, i, i),
                    "mode": "joined",
                    "sequence": "".join(LETS[t] for t in v),
                    "words": v,
                }
            )
    for a, v in enumerate(w):
        for code, vs in START.get(v, ()):
            if w[a + 1 : a + len(vs)] == vs[1:]:
                phrases.append(
                    {**positions(k, w, at, a, a + len(vs) - 1), "phrase": code}
                )
    clear = [(i, g) for i, g in events if w[i] not in WEAK]
    for mode, wants in SAMPLES.items():
        spans = defaultdict(set)
        for strength, es in [("clear", clear), ("broad", events)]:
            for a, b in windows(es, wants):
                spans[a, b].add(strength)
        for (a, b), parts in sorted(spans.items()):
            signs = [(t, tags(t)) for t in w[a : b + 1] if tags(t)]
            full = {c for t, cs in signs if t not in WEAK for c in cs}
            hits.append(
                {
                    **positions(k, w, at, a, b),
                    "screen": mode,
                    "within128": int(b - a < 128),
                    "strong": int("clear" in parts),
                    "broad": int("broad" in parts),
                    "cues": "".join(sorted(full)),
                    "name_order": "".join(NOUN[t] for t, _ in signs if t in NOUN),
                    "operations": " ".join(
                        dict.fromkeys(t for t, g in signs if "R" in g)
                    ),
                }
            )
    # One local repetition marker flanked by two or more relevant letter words.
    for j, g in events:
        if "R" not in g:
            continue
        for radius in (4, 16):
            ids = [
                i
                for i in range(max(0, j - radius), min(len(w), j + radius + 1))
                if w[i] in NOUN
            ]
            if len(set(NOUN[w[i]] for i in ids)) < 2:
                continue
            a, b = min(j, ids[0]), max(j, ids[-1])
            pairs.append(
                {
                    **positions(k, w, at, a, b),
                    "radius": radius,
                    "cue_p": at[j][0],
                    "cue_token": at[j][1],
                    "marker": w[j],
                    "letters": "".join(NOUN[w[i]] for i in ids),
                    "clear": " ".join(w[i] for i in ids if w[i] not in WEAK),
                    "filtered": " ".join(w[i] for i in sorted(ids + [j])),
                }
            )
    if k in ("BB00022", "BH00132", "BB00005"):
        ranges = {
            "BB00005": [
                (1417, 1421),
                (1422, 1422),
                (1500, 1508),
                (1509, 1527),
                (1528, 1535),
            ],
            "BB00022": [(1, 84), (85, 85), (86, 9999)],
            "BH00132": [(1, 25), (26, 37), (38, 9999)],
        }
        for lo, hi in ranges[k]:
            ids = [i for i, t in enumerate(at) if lo <= t[0] <= hi]
            if not ids:
                continue
            context.append(
                dict(
                    pin=k,
                    first=at[ids[0]][0],
                    last=at[ids[-1]][0],
                    tokens=len(ids),
                    **{
                        tag: " ".join(
                            dict.fromkeys(
                                w[i]
                                for i in ids
                                if tag in tags(w[i]) and w[i] not in WEAK
                            )
                        )
                        for tag in "ABDHYMER5OGLT8S"
                    },
                )
            )


def math_tables(out):
    rows = []
    for x in ALPHA:
        n = value(x)
        rows.append(
            {
                "letter": x,
                "value": n,
                "same_ratio": int(n * n == 4 and 2 * n == 4),
                "positive_integral": int(4 % n == 0),
                "strict_increase": int(4 % n == 0 and 1 < n < 4),
                "below_point_change": int(x in "بي"),
            }
        )
    write(out / "slot.csv", rows)
    perms = []
    for root in ("حمد", "محمد"):
        for order in sorted(set("".join(p) for p in permutations(root))):
            perms.append(
                dict(
                    inventory=root,
                    arrangement=order,
                    sum=value(order),
                    keep_h_before_d=int(order.index("ح") < order.index("د")),
                    center=int("حمد" in order),
                    additional_mim_first=int(order == "محمد") if len(root) == 4 else "",
                )
            )
    write(out / "arrangements.csv", perms)


def main(base, school, out):
    levels = defaultdict(Counter)
    allhits, phrases, seq, pairs, context, chains = [], [], [], [], [], []
    seen = set()
    for k, rows in units(base, school):
        assert k not in seen, k
        seen.add(k)
        examine(k, rows, allhits, phrases, seq, pairs, context, levels, chains)
    assert GROUPS.keys() <= seen
    for key, data, fields in (
        ("intervals", allhits, None),
        ("literal", phrases, None),
        (
            "runs",
            seq,
            [
                "pin",
                "p",
                "start",
                "end_p",
                "end",
                "width",
                "family",
                "mode",
                "sequence",
                "words",
            ],
        ),
        ("near", pairs, None),
        ("triples", chains, None),
        ("passages", context, None),
    ):
        write(out / (key + ".csv"), data, fields)
    aggregate = []
    for panel in sorted(levels):
        for mode in SAMPLES:
            selection = [
                r for r in allhits if r["pin"].startswith(panel) and r["screen"] == mode
            ]
            for width in (128, 300):
                for strict in (1, 0):
                    match = [
                        r
                        for r in selection
                        if r["width"] <= width
                        and r["strong" if strict else "broad"] == 1
                    ]
                    aggregate.append(
                        dict(
                            panel=panel,
                            screen=mode,
                            max_width=width,
                            include_weak=1 - strict,
                            intervals=len(match),
                            works=len({r["pin"] for r in match}),
                        )
                    )
    write(out / "counts.csv", aggregate)
    save(out / "coverage.json", dict(levels))
    math_tables(out)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
