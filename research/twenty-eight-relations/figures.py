"""Retain decimal figures. Count words and figures separately within each paragraph."""

from collections import Counter, defaultdict
from pathlib import Path
import re
import sys
from names import write, dump
from sources import inv
from into_tens import rank, NAMES, NUM
from diadem import PREF, INV
from amounts import LABELS
from pen import original
from directions import cue

DIGIT = re.compile(r"(\d+)")
LET = {p + name: g for p in PREF for name, g in LABELS.items()}
SPECIAL = {s for s, v in LET.items() if v in "هن"} | {s for s, v in NUM.items() if v in {5, 50}}
ASPECT = re.compile(
    r"^[وفبلك]?(ال|ل)?(بين[ةه]|بينات|ظاهر|زبر|ملفوظ|مكتوب|رقم|صورة|بسط|مبسوط|عدد|اعداد)(ه|ها|هما|هم|ي|ك|كم|ان|ين|تي|ا|تها|ته|تهما)?$"
)


def parse(raw):
    pieces = DIGIT.split(raw)
    if len(pieces) == 1:
        return inv.normalize(raw).split()
    return [
        t
        for i, chunk in enumerate(pieces)
        for t in ([str(int(chunk))] if i % 2 else inv.normalize(chunk).split())
    ]


def kind(t):
    if t.isdigit():
        return int(t), "figure"
    if t in LET:
        return NAMES[t][0], "letter"
    if t in NUM:
        return NUM[t], "number"
    return None, ""


def signs(w, i, j):
    return " ".join(f"{t}:{a}" for t in range(i, j + 1) if (a := cue(w[t])))


def screen(k, p, raw, data, counts):
    w = parse(raw)
    m = len(w)
    a = k[:2]
    if not w:
        return
    # Align with rank definition in into_tens.py, with digit at a named place also allowed.
    ds = [i for i, v in enumerate(w) if v.isdigit()]
    dest = {i: r for i in range(m) if (r := rank(w, i))}
    labels = [i for i, t in enumerate(w) if t in LET]
    mm = counts[a]
    mm["paragraphs"] += 1
    mm["digits"] += len(ds)
    mm["descriptors"] += len(dest)
    for i, r in dest.items():
        for channel in ("figure", "number", "letter", "value"):
            matches = [
                j
                for j in range(max(0, i - 40), i)
                if kind(w[j])[1] == channel
                or (channel == "value" and kind(w[j])[1] in {"figure", "number"})
            ]
            outputs = [j for j in labels if i < j <= i + 40]
            if not matches or not outputs:
                continue
            j, h = matches[-1], outputs[0]
            v = kind(w[j])[0]
            guess = INV.get(int(str(v)[0]) * r, "-") if v in INV else "-"
            mm[channel + "_attempts"] += 1
            mm[channel + "_hits"] += int(LET[w[h]] == guess)
            data["changes"].append(
                (
                    a,
                    k,
                    p,
                    channel,
                    j + 1,
                    i + 1,
                    h + 1,
                    w[j],
                    v,
                    w[i],
                    r,
                    w[h],
                    guess,
                    LET[w[h]],
                    int(LET[w[h]] == guess),
                    max(i - j, h - i),
                    signs(w, j, h),
                    " ".join(w[max(j - 3, 0) : min(h + 3, j + 37)]),
                )
            )
    if labels:
        aspects = [i for i, t in enumerate(w) if ASPECT.fullmatch(t)]
        for i in aspects:
            near = [j for j in labels if abs(i - j) <= 20]
            if near and (
                len(set(LET[w[j]] for j in near)) >= 2
                or any(w[i].endswith(s) for s in ("هما", "بينتها", "بينته", "زبر", "البينات"))
            ):
                data["units"].append(
                    (
                        a,
                        k,
                        p,
                        i + 1,
                        w[i],
                        "".join(LET[w[j]] for j in near),
                        " ".join(str(j + 1) for j in ds if abs(i - j) <= 20),
                        " ".join(w[max(0, i - 8) : i + 9]),
                    )
                )
    hits = [i for i, t in enumerate(w) if t in SPECIAL or t in {"5", "50"}]
    for i, j in zip(hits, hits[1:]):
        if j - i > 150 or kind(w[i])[0] == kind(w[j])[0]:
            continue
        start = max(0, i - 12)
        stop = min(j + 13, m)
        near = [t for t in range(start, stop) if t in dest]
        data["letters"].append(
            (
                a,
                k,
                p,
                i + 1,
                j + 1,
                kind(w[i])[1],
                kind(w[j])[1],
                w[i],
                w[j],
                kind(w[i])[0],
                kind(w[j])[0],
                j - i,
                " ".join(w[y] for y in near),
                signs(w, start, stop - 1),
                " ".join(w[max(0, i - 5) : min(j + 6, i + 31)]),
            )
        )
    # Wider paragraph census that doesn't require successive operands.
    forms = [(i, v, typ) for i in hits for v, typ in [kind(w[i])]]
    if forms and (dest or any(v == 50 and typ != "letter" for i, v, typ in forms)):
        data["blocks"].append(
            (
                a,
                k,
                p,
                " ".join(f"{i + 1}.{t}" for i, t in dest.items()),
                " ".join(f"{i + 1}.{w[i]}" for i, v, typ in forms),
                " ".join(f"{i + 1}.{w[i]}" for i in ds),
                "".join(LET[w[i]] for i in labels),
            )
        )


def main(collection):
    counts = defaultdict(Counter)
    data = defaultdict(list)
    for k, _, raw in inv.records(Path(collection)):
        for p, r in enumerate(inv.paragraphs(raw), 1):
            screen(k, p, r, data, counts)
    for p, r in original(collection).items():
        screen("AB00015", p, r, data, counts)
    for key, name, hd in [
        (
            "changes",
            "figures-at-place.csv",
            "channel prior at following left number place rank right expected observed hit radius motion snippet",
        ),
        (
            "letters",
            "figures-pairs.csv.gz",
            "start end a b left right before after distance nearby motion snippet",
        ),
        ("units", "figures-units.csv.gz", "position aspect signs figures snippet"),
        ("blocks", "figures-sections.csv", "destinations appearances figures signs"),
    ]:
        write(name, "panel work paragraph " + hd, data[key])
    dump("figures.json", counts)


if __name__ == "__main__":
    main(*sys.argv[1:])
