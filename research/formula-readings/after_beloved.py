"""Audit heading boundaries and compare four competing three-word continuations.
python3 -B after_beloved.py RAW BRL_ADDITIONAL OUT PRIVATE
"""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from numeral_advice import alphabet, records, write
from opening_pair import ONE, heading, plain

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "names-transfer"))
import xml.etree.ElementTree as ET

from transfer import tokens


def anthology(brl):
    def parts(el):
        if el.get("class") == "cf":
            return
        if el.tag.endswith("}p"):
            anchor = next(e.get("id") for e in el.iter() if e.get("class") == "sf")
            yield anchor, "".join(el.itertext())
        else:
            for k in el:
                yield from parts(k)

    sections = [a for a in ET.parse(brl).iter() if a.get("class") == "xc dd"]
    assert len(sections) == 876
    for i, node in enumerate(sections, 1):
        yield i, list(parts(node)), None


HEAD = ["هو", *ONE]
TEST = "شهد الله انه لا اله الا هو".split()
PICKS = {
    "ab9": "الرحمن رب الكرسي",
    "q3": "والملائكة واولو العلم",
    "ab10": "له الخلق والامر",
    "pb8": "له الملك والملكوت",
}
DIGEST = "238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7"


def strip(w):
    return w[1:] if w.startswith("و") else w


def forms(x):
    return [z for w in x if (z := strip(plain(w)))]


EXPECTED = {tuple(forms(x.split())): code for code, x in PICKS.items()}


def positions(x, t):
    return [i for i, w in enumerate(x) if w == t[0] and x[i : i + len(t)] == t]


def key(x):
    return sha256(" ".join(x).encode()).hexdigest()


def source(r, brl):
    _, v = alphabet(r)
    for p, f, l, b, w in records(r, ("BH",)):
        yield "PI", p, [v[n] for n in w]
    assert sha256(brl.read_bytes()).hexdigest() == DIGEST
    for i, rows, _ in anthology(brl):
        yield (
            "BRL",
            next((k for k, t in rows if k), "entry-" + str(i)),
            [w for k, t in rows for w in tokens(t)],
        )


def test():
    assert forms("والملائكة و أولو العلم".split()) == list(forms(PICKS["q3"].split()))
    assert positions(["ا", "ب", "ا", "ب", "ج"], ["ا", "ب"]) == [0, 2]
    assert len(EXPECTED) == 4
    assert all(len(o) == 3 for o in EXPECTED)


def run(r, brl, o, d):
    test()
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    marks = []
    whole = []
    nexts = []
    recurs = []
    hist = []
    freq = []
    private = {}
    titles = {}
    for panel, p, t in source(r, brl):
        raw = [plain(w) for w in t]
        x = [a for a in raw if a and a != "و"]
        y = [strip(w) for w in x]
        positions0 = [i for i, s in enumerate(raw, 1) if s and s != "و"]
        h = heading(x)
        head = x[:3] == HEAD
        joined = "".join(raw).startswith("".join(HEAD))
        nonstart = [i for i in positions(x, HEAD) if i]
        longer = bool(head and len(x) > 3 and x[3].startswith("ال"))
        heads = positions(y, list(ONE))
        after = positions(y, TEST)
        eight = y[:8] == HEAD + TEST[:5]
        # Exact at the boundaries of three original words. Separate report for longer strings.
        literal = raw[:3] == HEAD
        whole.append(
            [
                panel,
                p,
                int(head),
                int(literal),
                int(joined),
                int(longer),
                len(nonstart),
                len(heads),
                len(after),
                int(eight),
                int(h != ()),
            ]
        )
        if h:
            hist.append((panel, h))
        if head or joined or eight:
            titles[panel, p] = "".join(x[3:]) if head else "".join(x)[len("".join(HEAD)) :]
            marks.append(
                [panel, p, len(x), key(x[:13]), " ".join(str(positions0[i]) for i in heads)]
            )
        if head or joined or eight or after:
            row = private.setdefault(p, {"head": x[:18], "declarations": [], "pairs": []})
            for i in after:
                nxt = tuple(y[i + 7 : i + 10])
                nexts.append(
                    [
                        panel,
                        p,
                        positions0[i],
                        int(head),
                        int(eight and i == 3),
                        len(nxt),
                        EXPECTED.get(nxt, "other"),
                        key(nxt),
                    ]
                )
                row["declarations"].append((positions0[i], x[i : i + 15]))
            if head or joined:
                prev = -1
                for i in heads:
                    a = [j for j in after if prev < j < i]
                    short = [j for j in positions(y, TEST[3:]) if prev < j < i]
                    recurs.append([panel, p, positions0[i], len(a), len(short)])
                    row["pairs"].append((positions0[i], x[max(0, i - 5) : i + 6]))
                    prev = i
    for pane in ("PI", "BRL"):
        z = [q for q in whole if q[0] == pane]
        if pane == "BRL":
            assert len(z) == 876
        hh = Counter(pair for a, pair in hist if a == pane)
        for pair, n in sorted(hh.items()):
            freq.append([pane, key(pair), int(pair == ONE), n])
        print(
            pane,
            len(z),
            "head literal joined longer nonstart works_more declarations eight two",
            *[sum(q[j] > 0 for q in z) for j in range(2, 11)],
        )
        print("exactly19", sum(n == 19 for n in hh.values()), "of", len(hh))
        print(
            "continuations",
            Counter(q[-2] for q in nexts if q[0] == pane),
            "target",
            [q[:7] for q in nexts if q[0] == pane and q[4]],
        )
    cross = []
    for (a, p), x in titles.items():
        if a != "BRL":
            continue
        for (b, j), k in titles.items():
            if b != "PI":
                continue
            n = next((i for i, (u, v) in enumerate(zip(x, k)) if u != v), min(len(x), len(k)))
            cross.append([p, j, n, len(x), len(k)])
    for tag, fields, rr in (
        (
            "coverage",
            "panel id first literal joined longer internal pair_count attestations first8 two_titles",
            whole,
        ),
        ("starts", "panel id size prefix_digest pair_positions", marks),
        ("frequency", "panel heading_digest target n", freq),
        ("next", "panel id position starts_with_pair before_first size continuation digest", nexts),
        ("returns", "panel id pair_position long_declaration short_declaration", recurs),
        ("overlap", "brl pin same_chars brl_length pi_length", cross),
    ):
        write(o, "beloved-" + tag, fields, rr)
    (d / "beloved.json").write_text(json.dumps(private, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
