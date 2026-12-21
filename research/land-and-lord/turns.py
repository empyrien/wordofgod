"""Measure the reversal in BH00505 against adjacent addresses and compact triples."""

import json
import sys
import re
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product, pairwise
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import c, corpus, location, normalized  # noqa: E402
from openings import save  # noqa: E402

PAIR = ("بر", "رب")
SUFFIXES = "ك ه ي نا كم هم كن هن ها كما هما".split()
MODES = "strict close broad".split()
MARKS = {"يا", "فيا", "ويا"}
CONJ = ("", "و", "ف")
PREP = ("", "ب", "ل", "ك")
ALPH = "ابتثجحخدذرزسشصضطظعغفقكلمنهويءئؤةپچژگ"
PREFIXES = tuple(sorted({a + b for a in CONJ for b in PREP}))
ARTICLES = tuple(
    sorted({a + ("لل" if b == "ل" else b + "ال") for a in CONJ for b in PREP})
)
SINGLE = tuple([""] + SUFFIXES)
CUES = {
    "numeric": r"\d+|عدد|عد[ةه]|عدت|اعداد|حساب|ابجد|جمل|استنطاق|هندس|مقدار|رقم|ارقام|شمار|محسوب",
    "letter": r"حرف|حروف|احرف|الفبا|هجاء|هجاي",
    "reverse": r"عكس|منعكس|قلب|مقلوب|معكوس|تنكيس|منكوس|نك[سص]|تبديل|برگرد|وارون",
    "witr": r"وتر",
    "multiplicity": r"ثلا?ث|مثلث|مرتين|مرتان|مر[ةه]|دفعتين|مرات|مرتبه|دوبار|يكبار|سه|تكرار|تثني|تثليث|دومرتبه",
    "other_number": r"واحد|اثن|اثني|اثنا|اثنت|ارب[ع]|خمس|ست[ةه]|سبع|ثمان|تسع|عشر|مائ|م(?:ا?[يئ]|ا)ت[يا]ن|مات[يا]|الفان|الفين|دويست|دويصد|ستما?[يئ]?[هة]|ششصد|شصد|ي?[ك]صد|صد|دو|سه|چهار|پنج|شش|هفت|هشت|هزار",
}
CUE_RE = {
    k: re.compile(r"(?:[وف]?[بلك]?(?:ال|لل)?)?(?:" + v + r")(?:[ةهياكتمون]+)?$")
    for k, v in CUES.items()
}


def cue_terms(w, a, b):
    context = w[max(a - 48, 0) : b + 49]
    return {
        key: " ".join(sorted({t for t in context if expr.fullmatch(t)}))
        for key, expr in CUE_RE.items()
    }


def q_records(qfile):
    blob = Path(qfile).read_bytes()
    assert (
        sha256(blob).hexdigest()
        == "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
    )
    for s in json.loads(blob):
        words, at = [], []
        for v in s["verses"]:
            row = normalized(v["text"].replace("ۥ", "").replace("ۦ", "")).split()
            words.extend(row)
            at.extend((v["id"], i + 1) for i in range(len(row)))
        yield f"QU{s['id']:03}", words, at


def documents(base, school, qfile):
    yield from corpus(base, school)
    yield from q_records(qfile)


def recognized(t, mode):
    if mode == "strict":
        if len(t) == 2:
            yield t
        return
    prefs = ("",) if mode == "close" else PREFIXES
    arts = ("ال",) if mode == "close" else ARTICLES
    for p in prefs:
        if t.startswith(p):
            u = t[len(p) :]
            if 2 <= len(u) <= 5 and u[2:] in SINGLE:
                yield u[:2]
    for p in arts:
        if len(t) == len(p) + 2 and t.startswith(p):
            yield t[-2:]


@lru_cache(maxsize=240000)
def forms(t, mode):
    if not 2 <= len(t) <= 7 or t.isdecimal():
        return ()
    return tuple(
        sorted(
            {
                u
                for u in recognized(t, mode)
                if u[0] != u[1] and all(x in ALPH for x in u)
            }
        )
    )


def fields(w, at, a, b):
    return {
        "first": " ".join(w[a : a + 4]),
        "second": " ".join(w[b : b + 4]),
        "second_at": ".".join(map(str, at[b])),
        "gap": b - a,
    }


def idx(points):
    return ".".join(str(a) for a in points)


def addresses(k, w, at, sums, rev, fourths):
    marks = [i for i, x in enumerate(w[:-1]) if x in MARKS]
    nextmarkers = dict(pairwise(marks))
    stats = sums[k[:2]]
    stats["records"] += 1
    stats["tokens"] += len(w)
    stats["markers"] += len(marks)
    stats["with_markers"] += int(bool(marks))
    stats["pairs"] += len(nextmarkers)
    for a, b in nextmarkers.items():
        x, y = w[a + 1], w[b + 1]
        turned = len(x) >= 2 and x != y and not x.isdecimal() and x[::-1] == y
        close = tuple(t for t in forms(x, "close") if t[::-1] in forms(y, "close"))
        complete = b + 3 < len(w)
        same = complete and w[a + 3] == w[b + 3]
        stats["complete"] += complete
        stats["same_fourth"] += same
        stats["turned"] += turned
        stats["turned_same"] += turned and same
        stats["two_strict"] += turned and len(x) == 2
        stats["two_strict_same"] += turned and len(x) == 2 and same
        stats["two_close"] += bool(close)
        stats["two_close_same"] += bool(close) and same
        if turned or close:
            rev.append(
                dict(
                    **location(k, at, a, min(b + 3, len(w) - 1)),
                    **fields(w, at, a, b),
                    raw=int(turned),
                    stems=" ".join(close),
                    same=int(same),
                    **cue_terms(w, a, min(b + 3, len(w) - 1)),
                )
            )
        if same and w[a + 3] == "اين":
            stats["ayn"] += 1
            fourths.append(
                dict(
                    **location(k, at, a, b + 3),
                    **fields(w, at, a, b),
                    left=" ".join(w[a : a + 9]),
                    right=" ".join(w[b : b + 9]),
                )
            )
        if complete and w[b + 3] == "اين":
            stats["next_ayn"] += 1
    stats["all_ayn"] += sum(a + 3 < len(w) and w[a + 3] == "اين" for a in marks)
    if k == "BH00505":
        i = next(i for i, x in enumerate(marks) if at[x] == (18, 2))
        assert i + 3 < len(marks)
        return nextmarkers, [
            dict(
                start=idx(at[a]),
                first_words=" ".join(w[a : a + 7]),
                marker_number=j + 1,
            )
            for j, a in enumerate(marks)
            if i <= j <= i + 3
        ]
    return nextmarkers, None


def stream(w, mode):
    grouped = defaultdict(list)
    for i, t in enumerate(w):
        for x in forms(t, mode):
            key = min(x, x[::-1])
            group = grouped[key]
            if group and group[-1][0] == i:
                group[-1] = (i, "?")
            else:
                group.append((i, x))
    return grouped


def flag(initial, cands):
    if not cands:
        return ""
    return "".join("?" if x == "?" else "X" if initial == x else "R" for i, x in cands)


def triples(k, w, at, mode, groups, after, tots, allturns, selected, other, near):
    panel = k[:2]
    focus = tots[panel, mode]
    control = allturns[panel, mode]
    focus["works"] += 1
    for key, occ in groups.items():
        special = key == PAIR[0]
        control["pairs_present"] += 1
        control["ambiguous_positions"] += sum(t == "?" for i, t in occ)
        if special:
            focus["with_either"] += 1
            focus["B"] += sum(t == PAIR[0] for i, t in occ)
            focus["R"] += sum(t == PAIR[1] for i, t in occ)
            focus["both"] += len({t for _, t in occ}) == 2
            for (a, x), (b, y) in pairwise(occ):
                if x != y and b - a < 10:
                    focus["opposed"] += 1
                    cues = cue_terms(w, a, b)
                    if (
                        cues["numeric"]
                        or cues["letter"]
                        or cues["witr"]
                        or cues["reverse"]
                    ):
                        near.append(
                            dict(
                                **location(k, at, a, b),
                                rule=mode,
                                x=x,
                                y=y,
                                text=" ".join(w[a : b + 1]),
                                **cues,
                            )
                        )
        for j in range(len(occ) - 2):
            (a, x), (m, y), (b, z) = occ[j : j + 3]
            if b - a >= 10:
                continue
            control["triples"] += 1
            if "?" in (x, y, z):
                control["ambiguous_triples"] += 1
                continue
            turn = x == y and z != x
            if special:
                code = "".join("B" if t == PAIR[0] else "R" for t in (x, y, z))
                focus[code] += 1
                focus["triples"] += 1
                if turn:
                    focus["turns"] += 1
            if not turn:
                continue
            control["turns"] += 1
            later = occ[j + 3 : j + 5]
            step = flag(x, later)
            control["continues_R"] += step.startswith("R")
            ya = a > 0 and w[a - 1] in MARKS
            control["starts_ya"] += ya
            nxt = after.get(a - 1)
            reversed_next = nxt is not None and z in forms(w[nxt + 1], mode)
            same = nxt is not None and nxt + 3 < len(w) and w[a + 2] == w[nxt + 3]
            control["reversed_next"] += reversed_next
            control["same_fourth"] += same
            control["both"] += reversed_next and same
            control["both_after"] += reversed_next and same and nxt > b
            if special:
                focus["continues_R"] += step.startswith("R")
                focus["starts_ya"] += ya
                focus["both_frames"] += reversed_next and same
            if not (special or ya):
                continue
            future = [dict(t=w[i], pos=idx(at[i]), gap=i - b) for i, u in later]
            row = dict(
                **location(k, at, a, b),
                rule=mode,
                x=x,
                r=z,
                middle=idx(at[m]),
                text=" ".join(w[a : b + 1]),
                pattern="XXR" + step,
                next_words=" ".join(u["t"] for u in future),
                next_places=" ".join(u["pos"] for u in future),
                gaps=" ".join(str(u["gap"]) for u in future),
                ya=int(ya),
                later_ya=idx(at[nxt]) if nxt is not None else "",
                later_frame=" ".join(w[nxt : nxt + 4]) if nxt is not None else "",
                rev=int(reversed_next),
                same=int(same),
                **cue_terms(w, a, b),
            )
            (selected if special else other).append(row)


def summary(rows, stats, fields):
    return [
        {
            **dict(zip(rows, [key] if isinstance(key, str) else key, strict=True)),
            **{name: t[name] for name in fields},
        }
        for key, t in sorted(stats.items())
    ]


def compute(base, school, qfile, out):
    sums, tots, controls = [defaultdict(Counter) for _ in range(3)]
    rev, ayn, selected, other, near = [], [], [], [], []
    for k, w, at in documents(base, school, qfile):
        after, frames = addresses(k, w, at, sums, rev, ayn)
        if frames:
            save(out / "frames.json", frames)
        for mode in MODES:
            groups = stream(w, mode)
            triples(
                k, w, at, mode, groups, after, tots, controls, selected, other, near
            )
    data = {
        "addresses": summary(
            ["panel"],
            sums,
            "records tokens markers with_markers pairs complete same_fourth turned turned_same two_strict two_strict_same two_close two_close_same all_ayn next_ayn ayn".split(),
        ),
        "br": summary(
            ["panel", "rule"],
            tots,
            [
                "works",
                "with_either",
                "both",
                "B",
                "R",
                "opposed",
                "triples",
                *map("".join, product("BR", repeat=3)),
                "turns",
                "continues_R",
                "starts_ya",
                "both_frames",
            ],
        ),
        "all": summary(
            ["panel", "rule"],
            controls,
            "pairs_present ambiguous_positions triples ambiguous_triples turns continues_R starts_ya reversed_next same_fourth both both_after".split(),
        ),
        "reversed": rev,
        "ayn": ayn,
        "br-turns": selected,
        "others": other,
        "cues": near,
    }
    for f, t in data.items():
        c.write(out / (f + ".csv"), t)
    return data


if __name__ == "__main__":
    compute(*map(Path, sys.argv[1:]), HERE)
