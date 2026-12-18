"""Score all predictions. All selectors in screen.py use only the left side."""

from collections import Counter, defaultdict
from screen import HERE, OUT, earlier, lines, clean, selected, store
import re
import sys
import gzip
import json

sys.path.insert(0, str(HERE.parent / "alignments"))
from gate_month import EXCLUDE  # noqa: E402
from chart import WORD, BY_WORD, UNIQUE  # noqa: E402
from materials import family, load  # noqa: E402
from month_stride import MONTHS  # noqa: E402

DATA = HERE / "outcomes.json.gz"
PAIRS = load(HERE.parent / "alignments/results/month-stride.json.gz")["forecast"][
    "pairs"
][:19]
KEY = {d: t for d, n, t in PAIRS}
M = {v: k for k, v in KEY.items()}
NO = {p + s: i for p in ("", "ال") for i, s in enumerate(MONTHS, 1)}
TARGETS = {
    "title": (("الاعلي", "الابهي"), ("الاعظم", "الانور")),
    "noun": (("علاء", "بهاء"), ("عظمة", "نور")),
    "control": (("الانور",), ("الارفع",)),
}
TYPES = tuple(TARGETS)
VID = {m: BY_WORD[t] for m, t in KEY.items() if t in BY_WORD}
TURN = (3, 7, 13)
CHOICES = {
    m: (KEY[m % 19 + 1], "ال" + WORD[p + 19])
    for m, p in VID.items()
    if p + 19 in UNIQUE
}
assert CHOICES[3] == ("الاعظم", "الاعلي")
assert not {7, 13}.intersection(VID)


def normnoun(w):
    if w in NO:
        return w.removeprefix("ال")
    return w[1:] if w.startswith("و") and w[1:] in NO else w


def prefixes(words):
    return [(i, clean(t)) for i, t in enumerate(words, 1) if t != "و"]


def trial(x, j, typ):
    i, w = x[j]
    noun = typ == "noun"
    cvt = normnoun if noun else lambda t: t
    goal = NO if noun else BY_WORD
    prev = [cvt(t) for h, t in x[max(0, j - 2) : j]]
    pos = [(q, cvt(t)) for q, t in x[j + 1 : j + 20] if q - i <= 19 and cvt(t) in goal][
        :2
    ]
    imm = x[j + 1 : j + 3]
    return dict(word=w, prior=prev, imm=imm, wide=pos)


def evaluate(items, typ):
    out = {}
    for mode in ("imm", "wide"):
        win = Counter()
        for r in items:
            tok = [normnoun(w) if typ == "noun" else w for i, w in r[mode]]
            win["missing" if not tok else "usable"] += 1
            for label, order in zip(("model", "alternative"), TARGETS[typ]):
                if tok and tok[0] == order[0]:
                    win[label] += 1
                    if len(order) == 2 and tuple(tok) == order:
                        win[label + "2"] += 1
        out[mode] = win
    return out


def first(source, slots):
    index = {(e["place"][0], e["place"][1], e["place"][2]) for e in slots}
    data = {}
    variants = []
    for k, n, w in source:
        x = prefixes(w)
        for j, (i, t) in enumerate(x):
            if (k, n, i) in index:
                typ = (
                    "noun"
                    if normnoun(t) == "جمال"
                    else "title"
                    if t == "الاجمل"
                    else "control"
                )
                data[k, n, i] = trial(x, j, typ)
            if re.fullmatch("و?(?:[بك]ال|لل|هوال)اجمل", t):
                variants.append([k, n, i, trial(x, j, "title")])
    assert set(data) == index
    return data, variants


def check_old(source):
    examples = defaultdict(list)
    panel = defaultdict(Counter)
    for k, n, w in source:
        tag = "known" if family(k) in EXCLUDE else k[:2]
        x = prefixes(w)
        for j, (i, t) in enumerate(x):
            m = M.get(t)
            if m in CHOICES:
                h = CHOICES[m]
                immediate = x[j + 1][1] if j + 1 < len(x) else ""
                next_title = next(
                    (s for a, s in x[j + 1 : j + 20] if a - i <= 19 and s in BY_WORD),
                    "",
                )
                for col, b in [("imm", immediate), ("wide", next_title)]:
                    a = panel[f"{tag}-{m}-{col}"]
                    a["total"] += 1
                    if b in BY_WORD:
                        a["chart"] += 1
                    a[
                        "end"
                        if not b
                        else "same"
                        if b == h[0] == h[1]
                        else "calendar"
                        if b == h[0]
                        else "gate"
                        if b == h[1]
                        else "other"
                    ] += 1
            typ = "title" if m == 3 else "noun" if normnoun(t) == "جمال" else ""
            if typ:
                examples[tag + "-" + typ].append([k, n, i, trial(x, j, typ)])
    return dict(
        panel=panel,
        summary={
            s: evaluate([r[-1] for r in a], s.split("-")[1])
            for s, a in examples.items()
        },
        cases=examples,
    )


def verify():
    for sent, typ, label in [
        ("الاجمل و الاعلي والابهي", "title", "model2"),
        ("والاجمل والاعظم الانور", "title", "alternative2"),
        ("الجمال و العلاء و بهاء", "noun", "model2"),
        ("الاجمل الاعز الاعلي", "title", None),
    ]:
        e = trial(prefixes(sent.split()), 0, typ)
        for s, c in evaluate([e], typ).items():
            if label:
                assert c[label] == 1
            else:
                assert c["model"] == c["alternative"] == 0
    assert not trial(
        prefixes(("الاجمل " + "كلمة " * 19 + "الاعلي").split()), 0, "title"
    )["wide"]


def run(folder, path):
    verify()
    mask = json.loads(gzip.decompress(OUT.read_bytes()))
    data, variants = first(lines(folder), mask["rows"])
    panels = {}
    for typ in TYPES:
        for p in ("strict", "12", "all"):
            cases = [
                data[tuple(e["place"][:3])] for e in selected(mask["rows"], p, typ)
            ]
            panels[typ + "-" + p] = evaluate(cases, typ)
    old = check_old(earlier(path))
    assert any(
        k == "BH00033" and n == 79 and r["imm"][0][1] == "الاعلي"
        for k, n, i, r in old["cases"]["known-title"]
    )
    assert any(
        k == "BB00011" and n == 302 and r["wide"][0][1] == "الاعظم"
        for k, n, i, r in old["cases"]["known-title"]
    )
    return dict(
        choices=CHOICES,
        panels=panels,
        edition=[[*p, q] for p, q in data.items()],
        variants=variants,
        old=old,
    )


if __name__ == "__main__":
    d = run(*sys.argv[1:3])
    store(DATA, d, "--save" in sys.argv)
    print("Checked", len(d["edition"]), "candidates")
