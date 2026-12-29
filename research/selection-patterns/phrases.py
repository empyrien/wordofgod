"""How common are the cuts and the new joins? Digital and manuscript sensitivity checks."""

from collections import Counter
from pathlib import Path
import sys

from audit_positions import ALPHABET
from birdsong import represent
from blind import nums
from fourth import PINIT
from nineteen import closure, unique, AUTHORS
from residue import cuts
from sample_texts import table, firsts, lang, paras, records, source_map, tag, vocab, write

BORDER = {
    "BH00941": (
        613,
        "https://www.bahai.org/r/702134591",
        "e813447156c53d2ad9459d12da8373a03cf54f8d1068d300d271719ce5df4ac5",
    ),
    "BH00272": (
        1208,
        "https://www.bahai.org/r/878684678",
        "11be280b53d1510bb60b6b31a0c443e1187780d42e59d66b2405e139ac20720f",
    ),
}


def pages(out, src, forms):
    rows = []

    def measure(pin, label, words, href):
        d = tag(" ".join(words[:95]))
        if pin in BORDER and label == "library":
            assert d == BORDER[pin][2]
        vals = [sum(ALPHABET[c] for c in w) for w in words[:95]]
        for i in range(5):
            b = cuts(vals[19 * i : 19 * i + 19])
            rows.append([pin, label, href, d, i + 1, len(b), represent(sorted(b))])

    for pin, (first, link, digest) in BORDER.items():
        text = [forms[q] for q in src[pin][1][first : first + 98]]
        measure(pin, "inventory", text, "")
        if pin == "BH00941":
            assert text[24:26] == ["الذين", "هم"]
            text[24:26] = ["الذينهم"]
        measure(pin, "library", text, link)
    # Local variant effects only. No claim that the entire witness is identical.
    text = [forms[q] for q in src["BH00084"][1][PINIT : PINIT + 98]]
    assert text[39:41] == ["فضل", "الذي"]
    link = "https://www.datocms-assets.com/74307/1659040813-inba_v081.pdf#page=122"
    measure("BH00084", "insert_after_fadl", text[:40] + ["الله"] + text[40:], link)
    assert text[8] == "احسن"
    measure("BH00084", "unclear_omit_ahsan", text[:8] + text[9:], link)
    measure(
        "BH00084",
        "insert_with_unclear_omission",
        text[:8] + text[9:40] + ["الله"] + text[40:],
        link,
    )
    assert text[73] == "فابك"
    link = "https://www.datocms-assets.com/74307/1659547067-inba_v071.pdf#page=165"
    measure("BH00084", "repeat_anta", text[:73] + ["انت"] + text[73:], link)
    write(out, "word-variants", "pin label link hash block options cuts", rows)


def expressions(out, src, forms, raw, v):
    w = src["BH00084"][1][PINIT : PINIT + 76]
    intervals = [(6, 7), (26, 26), (45, 49), (64, 66)]
    patterns = {}
    for letter, (a, b) in zip("ABCD", intervals):
        for name, x in [
            ("removed", w[a - 1 : b]),
            ("joined", (w[a - 2], w[b])),
            ("left", (*w[a - 3 : a - 1], w[b])),
            ("right", (w[a - 2], *w[b : b + 2])),
        ]:
            patterns[letter, name] = tuple(x)
    assert [sum(v[q] for q in patterns[c, "removed"]) for c in "ABCD"] == [1463, 836, 1672, 1881]
    letters = {k: "".join(forms[i] for i in r) for k, r in patterns.items() if k[1] == "removed"}
    relative = "الذينهم"
    assert relative == letters["B", "removed"]
    count = Counter()
    observed = []
    detail = []
    for panel in AUTHORS:
        first = firsts(raw, panel)
        for pin, family, _, bounds, seq in records(raw, (panel,)):
            if pin not in first:
                continue
            group = panel if pin != "BH00084" else "example"
            for j, start, part in paras(bounds, seq):
                ws = [forms[q] for q in part]
                line = " " + " ".join(map(str, part)) + " "
                together = "".join(ws)
                for k, r in patterns.items():
                    mark = " " + " ".join(map(str, r)) + " "
                    if mark in line:
                        length = len(r)
                        freq = sum(
                            tuple(part[h : h + length]) == r
                            for h, y in enumerate(part)
                            if y == r[0]
                        )
                        count[group, k, "exact"] += freq
                for k, r in letters.items():
                    if r not in together:
                        continue
                    # Require complete outer words even when internal spaces differ.
                    boundaries = set()
                    pos = 0
                    for h in ws:
                        boundaries.add(pos)
                        pos += len(h)
                    boundaries.add(pos)
                    count[group, k, "letters"] += sum(
                        together.startswith(r, i) and i + len(r) in boundaries for i in boundaries
                    )
                if len(ws) < 57 or "ان" not in ws or lang(ws) not in ("ar", "fa"):
                    continue
                for idx in range(len(ws) - 56):
                    if ws[idx : idx + 2] != ["ان", "يا"]:
                        continue
                    vals = [v[q] for q in part[idx : idx + 57]]
                    if min(vals) <= 0:
                        continue
                    two = cuts(vals[19:38])
                    only = len(two) == 1
                    inner = ws[idx + 19 : idx + 38]
                    places = [
                        (h, z)
                        for h in range(19)
                        for z in range(h + 1, min(h + 4, 19) + 1)
                        if "".join(inner[h:z]) == relative
                    ]
                    used = only and (two[0][0], two[0][1]) in places
                    left = cuts(vals[:19])
                    third, n = unique(vals[38:])
                    goal = closure(left[0][2], two[0][2]) if len(left) == 1 and only else None
                    cells = [
                        int(bool(places)),
                        int(only),
                        int(used),
                        int(used and len(left) == 1),
                        int(used and len(left) == 1 and n == 1),
                        int(used and goal in third),
                        int(goal in third),
                    ]
                    observed.append([group, *cells])
                    if places or goal in third:
                        detail.append([group, pin, j, start + idx + 1, represent(two), *cells])
    fields = "relative unique picked first strict meets any_meets"
    write(out, "relative-sites", "panel pin paragraph first cuts " + fields, detail)
    rows = []
    for source in (*AUTHORS, "example"):
        sample = [r for r in observed if r[0] == source]
        rows.append([source, len(sample), *[sum(r[i] for r in sample) for i in range(1, 8)]])
    write(out, "relative-counts", "panel starts " + fields, rows)
    report = []
    for source in (*AUTHORS, "example"):
        for k in patterns:
            report.append(
                [
                    source,
                    *k,
                    count[source, k, "exact"],
                    count[source, k, "letters"] if k in letters else "",
                ]
            )
    write(out, "phrase-counts", "panel slot type exact rejoined", report)
    print(rows)


def reference(out):
    base = {(r["pin"], r["first"]): r["lang"] for r in table(out, "residue-groups")}
    rows = []
    for language in ("ar", "fa"):
        s = [
            r
            for r in table(out, "fourth-sites")
            if r["scope"] == "record" and base[r["pin"], r["first"]] == language
        ]
        values = [nums(r["fourth"])[2::3] for r in s]
        rows.append(
            [
                language,
                len(s),
                sum(len(v) == 1 for v in values),
                sum(len(v) == 1 and v[0] % 209 == 0 for v in values),
                sum(sum(x % 209 == 0 for x in v) == 1 for v in values),
            ]
        )
    write(out, "fourth-control", "lang eligible unique joint single209", rows)


def run(raw, out):
    f, v = vocab(raw)
    src = source_map(raw, set(BORDER) | {"BH00084"})
    pages(out, src, f)
    expressions(out, src, f, raw, v)
    reference(out)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
