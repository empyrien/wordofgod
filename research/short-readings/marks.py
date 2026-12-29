"""Read a sequence after marked words. Dot classification follows dotted-verse/scan.py."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import lang, paras, tag, vocab, write
from packets import prepare
from scales import corpus

DOTS = set("بتثجخذزشضظغفقنيةپچژ")
MODES = ("opposite", "alternate", "reverse")


def props(w, final=False):
    bits = [int(c in DOTS) for c in w.replace("لا", "ل")]
    if final and w.endswith("ي"):
        bits[-1] = 0
    uniform = bits[0] if len(w) >= 2 and len(set(bits)) == 1 else -1
    alternates = len(w) >= 5 and all(a != b for a, b in zip(bits, bits[1:]))
    reverse = len(w) >= 3 and w == w[::-1] and len(set(w)) > 1
    return (uniform, alternates, reverse, len(w))


def sites(vals):
    last = {}
    for i in range(3, len(vals) - 4):
        j, a, b, l = vals[i]
        v, _, _, m = vals[i + 1]
        kinds = []
        if a:
            kinds.append(("alternate", 1))
        if b:
            kinds.append(("reverse", 1))
        if i + 6 <= len(vals) and j + v == 1 and l + m >= 6:
            kinds.append(("opposite", 2))
        for code, n in kinds:
            if i - 3 < last.get(code, 0):
                continue
            yield code, i, i + n
            last[code] = i + n + 4


def extract(raw, out):
    forms, _ = vocab(raw)
    cls = [{i: props(x, a) for i, x in forms.items()} for a in (False, True)]
    census = Counter()
    picks = defaultdict(list)
    cases = []
    for p, b, w in corpus(raw):
        if p == "BH00564":
            continue
        samples = defaultdict(list)
        for j, x, t in paras(b, w):
            if len(t) < 8:
                continue
            language = lang([forms[q] for q in t])
            if language not in ("ar", "fa"):
                continue
            for h, d in enumerate(cls):
                for mode, i, k in sites([d[q] for q in t]):
                    samples[mode, language, h].append((j, x + i + 1, x + k))
        for mode, language, h in sorted(samples):
            ls = samples[mode, language, h]
            code = mode, language, p[:2], h
            census[code, "marks"] += len(ls)
            census[code, "works"] += 1
            ok = len(ls) >= 8 and len(w) >= 24
            census[code, "eligible"] += int(ok)
            cases.append([mode, language, p, h, len(ls), int(ok)])
            if h or not ok:
                continue
            picks[code[:-1]].append(
                (tag(f"{mode}/{language}/{p}"), p, ls[:8], samples.get((mode, language, 1), [])[:8])
            )
    results = {}
    windows = []
    counts = []
    for mode in MODES:
        for language in ("ar", "fa"):
            for au in ("BB", "BH"):
                key = (mode, language, au)
                pool = picks.get(key, [])
                chosen = ""
                if pool:
                    _, p, ls, alt = min(pool)
                    chosen = p
                    name = f"{mode}-{language}-{p}"
                    assert len(ls) == 8
                    arms = defaultdict(list)
                    for i, (j, a, b) in enumerate(ls, 1):
                        windows.append(
                            [
                                name,
                                i,
                                j,
                                a,
                                b,
                                int((j, a, b) in alt),
                                int(alt[i - 1 : i] == [(j, a, b)]),
                            ]
                        )
                        for k, start in [("main", b + 1), ("late", b + 2), ("before", a - 3)]:
                            arms[k] += list(range(start, start + 3))
                    results[name] = {k: (p, z, 12) for k, z in arms.items()}
                for h in [0, 1]:
                    counts.append(
                        [
                            *key,
                            h,
                            *[census[key + (h,), l] for l in ("marks", "works", "eligible")],
                            chosen if not h else "",
                        ]
                    )
    write(out, "mark-census", "marker lang author final_ya marks works eligible chosen", counts)
    write(out, "mark-works", "marker lang work final_ya hits eligible", cases)
    write(
        out, "mark-windows", "group number paragraph start stop still_in_eight same_slot", windows
    )
    print("Primary", [(r[0], r[1], r[2], *r[4:5], r[-2], r[-1]) for r in counts if r[3] == 0])
    return results


def run(raw, out, private):
    results = extract(raw, out)
    prepare(raw, results, out, private, "marks")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
