"""Count the two dialogue formulas and the paired titles within each work."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import CUE_RE, documents  # noqa: E402

CONJ = r"[وف]?"
CLITIC = r"[وف]?[بلك]?"
RULES = {
    "question": CONJ + "هل",
    "alternative": CONJ + "او",
    "denial": CONJ + r"(?:ينكر|انكر).*",
    "speech": CONJ + r"(?:قال|قالت|قلنا|قلن|نادت)",
    "sense": CONJ
    + r"(?:وجد(?:ت(?:م|ما|ن)?|نا|وا|ن)?|[اتني]جد(?:ين|ون|ان|ن|وا)?)(?:ني|نا|ك|كم|ه|ها|هم)?",
    "fragrance": CLITIC + r"(?:ال)?(?:عرف|رايحة|رائحة)(?:نا|ك|كم|ه|ها|هم)?",
    "as_if": CONJ + "كانك",
    "blessed": CONJ + "طوبي",
    "good_news": CONJ + r"(?:(?:[يتن])?بشر(?:ت|نا|وا|ون|وا)?|ابشر(?:وا|ت)?)",
    "agitation": CLITIC + r"(?:ال)?(?:اهتز|اهتزاز)(?:ت|وا|ه|ها)?",
    "breeze": CLITIC + r"(?:ال)?نسم[ةه](?:ه|ها)?",
    "reversal": CLITIC + r"(?:ال|لل)?تنكيس",
}
RULES = {name: re.compile(pattern) for name, pattern in RULES.items()}
PRONOUN = re.compile(CONJ + "ل?انت")
INTRO = re.compile(CONJ + "انك")
TITLE_B = re.compile(CLITIC + "مطهر")
TITLE_C = re.compile(CLITIC + "باني")
CARMEL = re.compile(CLITIC + r"(?:ال|لل)?كرمل")
MOUNT = re.compile(CLITIC + "كوم")
HIGHEST = re.compile(CONJ + "اعليهم")
NAMED_LETTER = re.compile(CONJ + r"(?:ب|ك)?(?:ال(?:صاد|الف|هاء)|لل(?:صاد|الف|هاء))")
ADJECTIVES = {"العليم", "الخبير"}
DIALOGUE = ("question", "alternative", "denial", "speech")
SENSORY = ("sense", "fragrance", "as_if", "blessed")
FIELDS = {
    "replies": "pin class reply before bare_alternatives sensory all_orders",
    "alternatives": "pin question alternative denial speech",
    "title-pairs": "pin order B C gap messages blocks reversal highest_lowest numeric letter number_word named_letter",
    "turns": "pin kind token news distance titles",
    "news": "pin news verb B C reversal highest_lowest",
}
KINDS = ("exact", "reverse", "only العليم", "only الخبير")


@lru_cache(maxsize=200000)
def lexical_marks(word):
    return tuple(name for name, rule in RULES.items() if rule.fullmatch(word))


def index(w):
    marks = defaultdict(list)
    for pos, word in enumerate(w):
        for name in lexical_marks(word):
            marks[name].append(pos)
        next_word = w[pos + 1 : pos + 2]
        if TITLE_B.fullmatch(word) and next_word == ["العلل"]:
            marks["B"].append(pos)
        if TITLE_C.fullmatch(word) and next_word == ["الهيكل"]:
            marks["C"].append(pos)
        if word == "ببر" and next_word == ["الله"]:
            marks["message"].append(pos)
        if CARMEL.fullmatch(word):
            marks["mount"].append(pos)
        if MOUNT.fullmatch(word) and next_word == ["الله"]:
            marks["mount"].append(pos)
        if HIGHEST.fullmatch(word):
            rest = w[pos + 1 : pos + 6]
            if rest[:4] == ["اسفلهم", "و", "اسفلهم", "اعليهم"] or rest[:3] == [
                "اسفلهم",
                "واسفلهم",
                "اعليهم",
            ]:
                marks["highest_lowest"].append(pos)
    return marks


def within(points, lo, hi):
    return [pos for pos in points if lo <= pos <= hi]


def combinations(marks, names, lo, hi):
    return product(*(within(marks[name], lo, hi) for name in names))


def increasing(points):
    return all(a < b for a, b in zip(points, points[1:]))


def token(w, coords, pos):
    return f"{coords[pos][0]}.{coords[pos][1]} {w[pos]}"


def quote(w, coords, points):
    return " / ".join(token(w, coords, pos) for pos in points)


def dialogues(pin, w, coords, marks, counts, tables):
    def show(points):
        return quote(w, coords, points)

    for question in marks["question"]:
        stop = question + 47
        for alternative, denial in combinations(
            marks, DIALOGUE[1:3], question + 1, stop
        ):
            if alternative >= denial:
                continue
            speeches = within(marks["speech"], denial + 1, stop)
            counts["alternative frames"] += 1
            counts["alternative frames with speech"] += bool(speeches)
            tables["alternatives"].append(
                (
                    pin,
                    show([question]),
                    show([alternative]),
                    show([denial]),
                    show(speeches),
                )
            )
    for pos, word in enumerate(w):
        if not PRONOUN.fullmatch(word):
            continue
        adjectives = w[pos + 1 : pos + 3]
        if adjectives == ["العليم", "الخبير"]:
            kind = "exact"
        elif adjectives == ["الخبير", "العليم"]:
            kind = "reverse"
        elif adjectives and adjectives[0] in ADJECTIVES:
            kind = "only " + adjectives[0]
        else:
            continue
        reply_start = pos - 1 if pos and INTRO.fullmatch(w[pos - 1]) else pos
        reply_end = pos + (1 if kind.startswith("only ") else 2)
        bare = [
            (question, alternative)
            for question, alternative in combinations(
                marks, DIALOGUE[:2], reply_start - 48, reply_start - 1
            )
            if question < alternative
            and not within(marks["denial"], alternative + 1, reply_start - 1)
        ]
        frames = []
        for question, alternative, denial in combinations(
            marks, DIALOGUE[:3], reply_start - 48, reply_start - 1
        ):
            if increasing((question, alternative, denial)):
                speech = within(marks["speech"], denial + 1, reply_start - 1)
                frames.append((question, alternative, denial, *speech))
        full = [frame for frame in frames if 1 <= len(frame) - 3 <= 2]
        missing = [frame for frame in frames if len(frame) == 3]
        counts[kind] += 1
        counts[kind + " bare alternatives"] += bool(bare)
        counts[kind + " with frame"] += bool(full)
        counts[kind + " missing speech"] += bool(missing)
        ordered, orders = [], Counter()
        if kind == "exact":
            for points in combinations(marks, SENSORY, reply_end + 1, reply_end + 72):
                if len(set(points)) < 4:
                    continue
                order = "".join(
                    str(i + 1) for i in sorted(range(4), key=points.__getitem__)
                )
                orders[order] += 1
                if order == "1234":
                    ordered.append(show(points))
            counts["sensory ordered replies"] += bool(ordered)
            counts["sensory other replies"] += any(order != "1234" for order in orders)
            counts.update({"sensory tuples " + order: n for order, n in orders.items()})
        before = " | ".join(
            f"{'complete' if frame in full else 'missing' if frame in missing else 'extra speech'} {show(frame)}"
            for frame in frames
        )
        tables["replies"].append(
            (
                pin,
                kind,
                show(range(reply_start, reply_end + 1)),
                before,
                " | ".join(show(points) for points in bare),
                " | ".join(ordered),
                " ".join(f"{order}={n}" for order, n in sorted(orders.items())),
            )
        )


def signed_distance(pos, start, stop):
    if pos < start:
        return pos - start
    return max(0, pos - stop)


def distances(w, coords, points, start, stop):
    return " | ".join(
        f"{token(w, coords, pos)} ({signed_distance(pos, start, stop):+d})"
        for pos in points
    )


def nearest(w, coords, rule, start, stop):
    points = [pos for pos, word in enumerate(w) if rule.fullmatch(word)]
    if not points:
        return ""
    distance = min(abs(signed_distance(pos, start, stop)) for pos in points)
    return distances(
        w,
        coords,
        (pos for pos in points if abs(signed_distance(pos, start, stop)) == distance),
        start,
        stop,
    )


def titles(pin, w, coords, marks, counts, tables):
    good_news = [
        (p, q)
        for p in marks["message"]
        for q in within(marks["good_news"], p - 6, p + 6)
    ]
    agitation = [
        (p, q)
        for p in marks["agitation"]
        for q in within(marks["breeze"], p - 8, p + 8)
    ]
    counts["B titles"] += len(marks["B"])
    counts["C titles"] += len(marks["C"])
    for message in marks["message"]:
        related = [verb for pos, verb in good_news if pos == message]
        tables["news"].append(
            (
                pin,
                quote(w, coords, [message, message + 1]),
                quote(w, coords, related),
                *(
                    distances(w, coords, marks[name], message, message)
                    for name in ("B", "C", "reversal", "highest_lowest")
                ),
            )
        )
    counts["news anchors"] += len(marks["message"])
    counts["news blocks"] += len(good_news)
    pairs = [(b, c) for b in marks["B"] for c in within(marks["C"], b - 100, b + 100)]
    counts["title pair records"] += bool(pairs)
    for b, c in pairs:
        start, end = min(b, c), max(b, c) + 1
        order = "BC" if b < c else "CB"
        counts["title order " + order] += 1
        blocks = []
        for a, verb in good_news:
            if max(end, a + 1, verb) - min(start, a, verb) >= 120:
                continue
            d_points = [
                d
                for d in marks["mount"]
                if max(end, a + 1, verb, d + (w[d + 1 : d + 2] == ["الله"]))
                - min(start, a, verb, d)
                < 120
            ]
            e_points = [
                (e, breeze)
                for e, breeze in agitation
                if max(end, a + 1, verb, e, breeze) - min(start, a, verb, e, breeze)
                < 120
            ]
            # Preserve partial A/B/C/D/E sequences and every qualifying full one.
            for d, (e, breeze) in product(
                d_points or [None], e_points or [(None, None)]
            ):
                ds = [] if d is None else [d]
                es = [] if e is None else [e, breeze]
                span = [a, a + 1, verb, start, end, *ds, *es]
                if d is not None and w[d + 1 : d + 2] == ["الله"]:
                    span.append(d + 1)
                if max(span) - min(span) >= 120:
                    continue
                placements = [(min(a, verb), "A"), (b, "B"), (c, "C")]
                if ds:
                    placements.append((d, "D"))
                if es:
                    placements.append((min(es), "E"))
                seq = "".join(name for _, name in sorted(placements))
                same_side = ds and es and (max(*ds, *es) < start or min(*ds, *es) > end)
                qualifying = bool(same_side and max(a + 1, verb) < min(start, *ds, *es))
                text = f"{seq}{'*' if qualifying else ''} " + quote(
                    w, coords, [a, verb, *ds, *es]
                )
                blocks.append(text)
        block_orders = {block.split()[0] for block in blocks}
        counts["title pairs with full blocks"] += any(
            order.endswith("*") for order in block_orders
        )
        counts["title pairs with A BCDE"] += "ABCDE*" in block_orders
        counts["title pairs with A EDCB"] += "AEDCB*" in block_orders
        for marker in ("reversal", "highest_lowest"):
            for window in (48, 120):
                counts[f"title pairs with {marker} ±{window}"] += any(
                    abs(signed_distance(p, start, end)) <= window for p in marks[marker]
                )
            counts[f"title pairs with {marker} in record"] += bool(marks[marker])
        tables["title-pairs"].append(
            (
                pin,
                order,
                quote(w, coords, [b, b + 1]),
                quote(w, coords, [c, c + 1]),
                abs(c - b),
                distances(w, coords, marks["message"], start, end),
                " | ".join(blocks),
                distances(w, coords, marks["reversal"], start, end),
                distances(w, coords, marks["highest_lowest"], start, end),
                nearest(w, coords, CUE_RE["numeric"], start, end),
                nearest(w, coords, CUE_RE["letter"], start, end),
                nearest(w, coords, CUE_RE["other_number"], start, end),
                nearest(w, coords, NAMED_LETTER, start, end),
            )
        )
    for marker in ("reversal", "highest_lowest"):
        for p in marks[marker]:
            counts[marker] += 1
            for window in (48, 120):
                counts[f"{marker} with news ±{window}"] += any(
                    abs(q - p) <= window for q in marks["message"]
                )
            counts[f"{marker} with news in record"] += bool(marks["message"])
            tables["turns"].append(
                (
                    pin,
                    marker,
                    token(w, coords, p),
                    distances(w, coords, marks["message"], p, p),
                    min((abs(q - p) for q in marks["message"]), default=""),
                    " | ".join(
                        f"{token(w, coords, b)} / {token(w, coords, c)} ({signed_distance(p, min(b, c), max(b, c) + 1):+d})"
                        for b, c in pairs
                    ),
                )
            )


def compute(base, school, qfile, out):
    counts = defaultdict(Counter)
    tables = {name: [] for name in FIELDS}
    for pin, words, coords in documents(base, school, qfile):
        panel = counts[pin[:2]]
        panel["records"] += 1
        panel["tokens"] += len(words)
        if not any(
            any(
                stem in word
                for stem in ("انت", "ببر", "مطهر", "باني", "تنكيس", "اعليهم", "هل")
            )
            for word in words
        ):
            continue
        marks = index(words)
        dialogues(pin, words, coords, marks, panel, tables)
        titles(pin, words, coords, marks, panel, tables)
    for name, fields in FIELDS.items():
        write_tsv(out / (name + ".tsv"), [fields.split(), *sorted(tables[name])])
    panels = sorted(counts)
    metrics = set().union(*counts.values())
    metrics.update(
        kind + suffix
        for kind in KINDS
        for suffix in ("", " bare alternatives", " with frame", " missing speech")
    )
    write_tsv(
        out / "panel-counts.tsv",
        [
            ["measure", *panels],
            *(
                [metric, *(counts[panel][metric] for panel in panels)]
                for metric in sorted(metrics)
            ),
        ],
    )


def write_tsv(path, rows):
    path.write_text(
        "".join("\t".join(map(str, row)) + "\n" for row in rows), encoding="utf-8"
    )


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("inventory", "school", "quran"):
        parser.add_argument(field, type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments()
    compute(args.inventory, args.school, args.quran, HERE)
