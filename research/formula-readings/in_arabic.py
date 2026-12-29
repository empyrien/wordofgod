"""Replay the two selectors, quantify their disagreement, and prepare the shuffled Arabic tests."""

import csv
import json
import sys
import unicodedata
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from string import ascii_uppercase

from moon_limits import source
from numeral_advice import write

HOME = Path(__file__).resolve().parent
EXTERNAL = {
    "g": ("gulistan-ch1.txt", "9d4f075fa8b049f231bd7be0d18769683877b44d6eb61a3718689c5901fe68b4"),
    "k": (
        "kashifi-q12-1-28.txt",
        "785fb8179464c717ab275049800f4a83d676f1bb71527594cbcb391e84f13644",
    ),
}


def h(x):
    return sha256(x.encode()).hexdigest()


def texts(r, folder):
    m = {"d": [], "b": []}
    for line in (r / "forms.tsv").open():
        if line[:7] in ("BH00238", "BH00336"):
            code, _, *words = line.rstrip().split("\t")
            m["d" if code == "BH00238" else "b"].extend(words)
    for c, (f, digest) in EXTERNAL.items():
        t = (folder / f).read_bytes()
        assert sha256(t).hexdigest() == digest
        m[c] = t.decode().split()
    assert {k: len(z) for k, z in m.items()} == {"d": 2565, "b": 1931, "g": 7378, "k": 4878}
    return m


def readers():
    spans = defaultdict(list)
    ends = []
    for r in csv.DictReader((HOME / "data/mixed-input.csv").open()):
        c = r["packet"][0]
        i = int(r["selector"])
        a, b = int(r["first"]), int(r["last"])
        if r["kind"] == "cut":
            ends.append(b)
            continue
        if not int(r["short"]):
            spans[c, i, 0].append((a, b))
        if c == "k":
            spans[c, i, 1].append((a, b))
    for (c, i, frag), z in spans.items():
        z.sort()
        # Both calibration readers marked a two-word fragment within a longer run.
        # A selected token only enters the reconstruction once.
        if frag:
            unique = []
            for a, b in z:
                if unique and a <= unique[-1][1]:
                    unique[-1] = (unique[-1][0], max(unique[-1][1], b))
                else:
                    unique.append((a, b))
            z[:] = unique
        assert all(a <= b for a, b in z)
        assert all(a > y for (_, y), (a, b) in zip(z, z[1:])), (c, i, frag)
    assert ends == sorted(set(ends)) and ends[-1] == 1931
    return spans, ends


def metrics(x, y):
    def coords(t):
        return {(i, s) for b in t for i, s in enumerate(b)}

    def positions(t):
        return {i for a, b in t for i in range(a, b + 1)}

    def dice(a, b):
        return 2 * len(a & b) / (len(a) + len(b))

    a, b = positions(x), positions(y)
    return [
        len(x),
        len(y),
        len(a),
        len(b),
        len(a & b),
        dice(coords(x), coords(y)),
        dice(set(x), set(y)),
        dice(a, b),
    ]


def fold(w):
    return "".join(
        x
        for x in unicodedata.normalize("NFC", w)
        if x != "ـ" and unicodedata.category(x).startswith("L")
    ).translate(str.maketrans("أإآٱیىکة", "ااااييكه"))


def lcs(x, y):
    prev = [0] * (len(y) + 1)
    for a in x:
        z = [0]
        for i, b in enumerate(y, 1):
            z.append(prev[i - 1] + 1 if a == b else max(prev[i], z[-1]))
        prev = z
    return prev[-1]


def make(m, spans, ends):
    groups = {}
    for c in "dg":
        z = spans[c, 1, 0]
        groups[c] = z
        if spans[c, 2, 0] != z:
            groups[c + "2"] = spans[c, 2, 0]
    a = 1
    bset = []
    for s, e in groups["d"]:
        if a > len(m["b"]):
            break
        b = min((z for z in ends if z >= a), key=lambda z: (abs((z - a) - (e - s)), z))
        bset.append((a, b))
        a = b + 1
    groups["b"] = bset
    return groups


def deck(m, groups):
    # Three independent shuffles within each group. Do not provide source coordinates.
    cards = []
    packets = {}
    layout = []
    whole = {}
    for c, z in groups.items():
        excerpts = [" ".join(m[c[0]][a - 1 : b]) for a, b in z]
        whole[c] = excerpts
        for j, x in enumerate(excerpts):
            layout.append((c, j + 1, *z[j], len(x.split()), h(x)))
        for a in range(0, len(z), 10):
            k = min(a + 10, len(z))
            n = k - a
            if n < 4:
                continue
            for r in (1, 2, 3):
                tag = f"{c}_{a // 10 + 1}_{r}"
                ids = sorted(range(a, k), key=lambda i: h(f"281736:shuffle:{tag}:{i}"))
                packet = "\n".join(lbl + "  " + excerpts[i] for lbl, i in zip(ascii_uppercase, ids))
                packets[tag] = packet
                cards.extend(
                    (tag, c, r, n, a // 10 + 1, let, i + 1, h(packet))
                    for let, i in zip(ascii_uppercase, ids)
                )
    return cards, packets, layout, whole


def run(r, ctrl, j, t, o, d):
    m = texts(r, ctrl)
    spans, ends = readers()
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    agreement = []
    for c in "dgk":
        for i in (2, 3) if c == "d" else (2,):
            for fragments in (0, 1) if c == "k" else (0,):
                agreement.append(
                    [c, 1, i, fragments, *metrics(spans[c, 1, fragments], spans[c, i, fragments])]
                )
    print(agreement)
    write(
        o,
        "mixed-agreement",
        "source a b shorter_fragments spans_a spans_b words_a words_b in_both boundary_F1 span_F1 word_F1",
        agreement,
    )
    q = source(j, t)["simple"]
    ref = [fold(y) for n in range(1, 29) for y in q[12, n]]
    calibration = []
    for i in (1, 2):
        for frag in (0, 1):
            ss = spans["k", i, frag]
            selec = [y for a, b in ss for y in m["k"][a - 1 : b]]
            u = list(filter(None, map(fold, selec)))
            keep = lcs(u, ref)
            calibration.append(
                [
                    i,
                    frag,
                    len(ss),
                    len(selec),
                    len(u),
                    len(ref),
                    keep,
                    len(ref) - keep,
                    len(u) - keep,
                ]
            )
    write(
        o,
        "mixed-calibration",
        "reader shorter_fragments spans selected folded_selected quran_words LCS missing extra",
        calibration,
    )
    print(calibration)
    groups = make(m, spans, ends)
    cards, packets, layout, whole = deck(m, groups)
    write(o, "mixed-decks", "packet source reader size block label index packet_sha256", cards)
    write(o, "mixed-layout", "source index first last length sha256", layout)
    (d / "mixed-packets.json").write_text(json.dumps(packets, ensure_ascii=False) + "\n")
    (d / "mixed-complete.json").write_text(json.dumps(whole, ensure_ascii=False) + "\n")
    print(len(packets), {k: len(z) for k, z in whole.items()})


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
