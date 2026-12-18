"""Measure the first two titles, the predicted third, and the move of a single alif."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from sentences import save, get, normalize
from materials import cache, load
from patterns import clean
from refrains import tanzil, cleanq
from two_scales import num

BASE = "علي"


def variations(r):
    assert len(r) == 3
    return [r[:j] + "ا" + r[j:] for j in (0, 1, 2, 3)]


def only_letters(r):
    return len(r) == 3 and r[0] != "ا"


def as_key(w):
    return w[2:] if w.startswith("ال") else ""


def look(words):
    """Positions here are zero based. Store the two shapes as roots, not inferred stems."""
    for i, w in enumerate(words):
        if i == 0:
            continue
        prev = as_key(words[i - 1])
        curr = as_key(w)
        if len(curr) == 4 and curr[1] == "ا":
            r = curr[0] + curr[2:]
            if not only_letters(r):
                continue
            for mode, base in [("short", r), ("strong", r[:2] + "ي" + r[2:])]:
                if prev == base:
                    yield mode, r, i - 1, "ال" + variations(r)[0]


def slide(a, b):
    """All possible insertion positions other than 1 and their reverse."""
    if len(a) != 4 or a[1] != "ا" or len(b) != 4:
        return
    r = a[0] + a[2:]
    if not only_letters(r) or a == b:
        return
    for j, s in enumerate(variations(r)):
        if j != 1 and b == s:
            yield j, r


def type_scores(d):
    out = {}
    for lab, choose in [
        ("known", lambda r: r == BASE),
        ("others", lambda r: r != BASE),
        ("single", lambda r: r != BASE and "ا" not in r),
    ]:
        sel = {r: arr for r, arr in d.items() if choose(r)}
        if not sel:
            continue
        out[lab] = dict(
            types=len(sel),
            hits=sum(any(v[-1] for v in m) for m in sel.values()),
            all=sum(len(m) for m in sel.values()),
            right=sum(sum(it[-1] for it in m) for m in sel.values()),
            closed=sum(sum(it[-2] for it in m) for m in sel.values()),
        )
    return out


def shape(records):
    counts = defaultdict(lambda: defaultdict(list))
    words = defaultdict(Counter)
    digrams = defaultdict(lambda: defaultdict(list))
    for k, n, t in records:
        w = t.split()
        for mode, r, i, target in look(w):
            pos = i + 2
            after = w[pos] if pos < len(w) else None
            rec = [k, n, i + 1, after, after is None, after == target]
            counts[mode][r].append(rec)
            if i > 0 and w[i - 1] == "هو":
                counts[mode + "_hu"][r].append(rec)
        for lab, row in [("articles", list(map(as_key, w))), ("bare", w)]:
            words[lab].update(x for x in row if len(x) == 4)
            for i, (a, b) in enumerate(zip(row, row[1:]), 1):
                if len(a) != 4 or len(b) != 4:
                    continue
                for dr, left, right in [("forward", a, b), ("back", b, a)]:
                    for j, s in slide(left, right):
                        digrams[lab, j, dr][s].append([k, n, i])
    tests = {}
    for m in ["short_hu", "short", "strong_hu", "strong"]:
        tests[m] = dict(summary=type_scores(counts[m]), matches=counts[m])
    compare = {}
    for lab, v in words.items():
        rs = {w[0] + w[2:] for w in v if w[1] == "ا" and w[0] != "ا"}
        compare[lab] = {}
        for j in (0, 2, 3):
            fw = digrams[lab, j, "forward"]
            rw = digrams[lab, j, "back"]
            summary = {}
            for tag, keep in [
                ("known", lambda r: r == BASE),
                ("others", lambda r: r != BASE),
                ("single", lambda r: r != BASE and "ا" not in r),
            ]:
                use = {
                    r for r in rs if keep(r) and variations(r)[1] != variations(r)[j]
                }
                elig = {r for r in use if variations(r)[j] in v}
                first = elig & fw.keys()
                back = elig & rw.keys()
                summary[tag] = dict(
                    types=len(use),
                    possible=len(elig),
                    forward=len(first),
                    reverse=len(back),
                    both=len(first & back),
                    fw=sum(len(fw[a]) for a in first),
                    rw=sum(len(rw[a]) for a in back),
                    bases=sorted(elig),
                )
            compare[lab][j] = dict(summary=summary, forward=fw, reverse=rw)
    return dict(test=tests, compare=compare)


def ends(original, result):
    src = {
        tuple(z.split()) for z in result["observations"]["BB"]["B_left"] if len(z) != 10
    }
    other = src | {s[::-1] for s in src}
    parts = defaultdict(lambda: defaultdict(list))
    for k, n, t in cache(original):
        if k[:2] != "BH":
            continue
        w = t.split()
        for i, c in enumerate(w[:-2]):
            if c != "هو":
                continue
            p = as_key(w[i + 1]), as_key(w[i + 2])
            if p not in other or not clean(p):
                continue
            here = [k, n, i + 1]
            parts["all"][p].append(here)
            if i + 3 == len(w):
                parts["final"][p].append(here)
                if i == 0:
                    parts["entire"][p].append(here)
            elif w[i + 3].startswith("ال"):
                parts["another"][p].append([*here, w[i + 3]])
    out = {}
    for lab, m in parts.items():
        eligible = sorted(
            p for p in src if p[::-1] not in src and (p in m) != (p[::-1] in m)
        )
        out[lab] = dict(
            same=len(src & m.keys()),
            reverse=sum(p[::-1] in m for p in src),
            overlap=sum(p in m and p[::-1] in m for p in src),
            decisive=len(eligible),
            oriented=sum(p in m for p in eligible),
            pairs={" ".join(p): v for p, v in sorted(m.items())},
        )
    assert out["all"]["oriented"] == 14 and out["all"]["decisive"] == 15
    return out


def library(folder):
    tree = get(folder, "additional-tablets-bahaullah")
    out = {}
    for a in tree.iter():
        if not a.tag.endswith("}p"):
            continue
        raw = "".join(a.itertext()).strip()
        if normalize(raw).startswith("هو العلي العالي"):
            key = next(p.attrib["id"] for p in a.iter() if "id" in p.attrib)
            out[key] = raw
    assert set(out) == {"810412462", "271306135"}
    return out


def script():
    b = ["علي", "عالي", "اعلي"]
    n = list(map(num, b))
    assert n == [110, 111, 111]
    return dict(
        stems=b,
        normalized=n,
        articles=[v + 31 for v in n],
        count_shadda=[n[0] + 10, n[1], n[2]],
        last_as_alif=[*n[:2], n[2] - 9],
        count_initial_hamza_separately=[*n[:2], n[2] + 1],
    )


def quran(path):
    tanzil(path)
    for ln in Path(path).read_text(encoding="utf8").splitlines():
        if ln[:1].isdigit():
            c, j, t = ln.split("|")
            yield int(c), int(j), cleanq(t)


def validate():
    r = "كتب"
    assert list(look("هو الكتب الكاتب الاكتب".split())) == [("short", r, 1, "الاكتب")]
    assert list(look("هو القدير القادر الاقدر".split())) == [
        ("strong", "قدر", 1, "الاقدر")
    ]
    pos = shape(
        [
            ("xx", 1, "هو الكتب الكاتب الاكتب"),
            ("xx", 2, "هو الكتب الكاتب الاكتث"),
            ("xx", 3, "الاكتب الكاتب"),
        ]
    )
    a = pos["test"]["short_hu"]["summary"]["single"]
    assert (a["all"], a["right"]) == (2, 1)
    x = pos["compare"]["articles"][0]["summary"]["single"]
    assert (x["forward"], x["reverse"], x["both"]) == (1, 1, 1)


def run(folder, original, related, path, out):
    validate()
    result = load(out / "patterns.json.gz")
    sources = {
        who: shape((k, n, t) for k, n, t in cache(original) if k.startswith(who))
        for who in ["BB", "BH"]
    }
    sources["AB"] = shape(cache(related, True))
    sources["Q"] = shape(quran(path))
    return dict(
        readings=library(folder),
        conventions=script(),
        bounds=ends(original, result),
        sources=sources,
    )


if __name__ == "__main__":
    dest = Path(sys.argv[5])
    save(dest / "alif.json.gz", run(*sys.argv[1:5], dest))
