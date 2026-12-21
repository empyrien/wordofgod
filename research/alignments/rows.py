"""Exact spelling of letter sequences and the corpus behind the drawing. See rows-plan.md."""

from collections import Counter, defaultdict
from itertools import groupby
from bisect import bisect_right
from pathlib import Path
import re
import sys

from sentences import normalize, save, value, vector
from materials import cache
from number_words import all_original, raw_digits, A, TH, TY, both, either, CO

PIN = "BB00381"
TITLES = "الحافظ الناصر المعين المستعان".split()
ROWS = ["بسم الله الاقدس الاعلي", "واحد احد فرد وتر صمد علي", "اهدنا الصراط المستقيم"]
WANTED = "دعاي حفظ"


def letters(t):
    return t.replace(" ", "")


def num(t):
    return value(vector(letters(t)))


def get_record(path):
    return {n: t for k, n, t in cache(path) if k == PIN}


def singles(ws):
    pos = 0
    for one, run in groupby(ws, key=lambda w: len(w) == 1):
        size = sum(1 for _ in run)
        if one and size >= 5:
            yield pos, pos + size
        pos += size


def neighbor(ws, start, end, side):
    n = end - start
    # A preceding word string keeps normal reading order.
    if side == "after":
        left = right = end
        while n > 0 and right < len(ws):
            n -= len(ws[right])
            right += 1
    else:
        left = right = start
        while n > 0 and left > 0:
            left -= 1
            n -= len(ws[left])
    if n == 0:
        return "".join(ws[left:right]), left + 1, right


def occurrences(haystack, seq):
    start = 0
    while (pos := haystack.find(seq, start)) >= 0:
        yield pos, pos + len(seq)
        start = pos + 1


def roster(text, series, pos, bounds):
    """All contiguous matches of length 3+, compressed to maximal runs plus starting positions."""
    if not any(t in text for t in series["bare"]):
        return
    for mode, terms in series.items():
        for i in range(len(terms) - 2):
            prefix = "".join(terms[i : i + 3])
            for left, right in occurrences(text, prefix):
                if left not in bounds or right not in bounds:
                    continue
                j = i + 3
                while (
                    j < len(terms)
                    and text.startswith(terms[j], right)
                    and right + len(terms[j]) in bounds
                ):
                    right += len(terms[j])
                    j += 1
                yield [mode, i + 1, j, pos(left), pos(right - 1)]


def panel(it, queries, names):
    stats = Counter()
    lengths = Counter()
    runs = []
    hits = defaultdict(list)
    names_hits = []
    for k, group in groupby(it, key=lambda r: r[0]):
        stats["works"] += 1
        text = []
        positions = []
        singleton = set()
        for _, n, t in group:
            stats["paragraphs"] += 1
            ws = t.split()
            for i, w in enumerate(ws):
                positions.append((n, i + 1))
                if len(w) == 1:
                    singleton.add(len(text))
                text.append(w)
            for a, b in singles(ws):
                lengths[b - a] += 1
                seq = "".join(ws[a:b])
                tests = {}
                for side in ("before", "after"):
                    pair = neighbor(ws, a, b, side)
                    if pair:
                        q, left, r = pair
                        tests[side] = [
                            left,
                            r,
                            sum(x != y for x, y in zip(seq, q)),
                            sum(x != y for x, y in zip(seq[::-1], q)),
                        ]
                runs.append([k, n, a + 1, b, tests])
        stats["tokens"] += len(text)
        body = "".join(text)
        offsets = [0]
        for w in text:
            offsets.append(offsets[-1] + len(w))
        bounds = set(offsets)

        def pos(x):
            return positions[bisect_right(offsets, x) - 1]

        for tag, pattern in queries.items():
            if pattern not in body:
                continue
            for a, b in occurrences(body, pattern):
                left, r = bisect_right(offsets, a) - 1, bisect_right(offsets, b - 1) - 1
                state = (
                    "separate"
                    if all(i in singleton for i in range(left, r + 1))
                    else "words"
                )
                hits[tag].append(
                    [
                        k,
                        *pos(a),
                        *pos(b - 1),
                        a + 1,
                        b,
                        a in bounds and b in bounds,
                        state,
                    ]
                )
        for line in roster(body, names, pos, bounds):
            names_hits.append([k, *line])
    return dict(
        extent=stats,
        counts=sorted(lengths.items()),
        singles=runs,
        phrases={s: hits[s] for s in queries},
        names=names_hits,
    )


def numerals(folder):
    # Match number words even when Arabic and Persian parts are mixed or inverted.
    thou = either(A, "هزار", "يكهزار")
    ones = either("واحد[اةه]?", "احد[ةه]?", "يك")
    pats = {
        1073: both(thou, either(both(TH, "سبع[يو]ن"), "هفتاد" + CO + "سه")),
        1031: both(thou, either(both(ones, TY), "سي" + CO + "يك")),
        1114: both(
            thou,
            both(
                either("ما?[ئءي]?[هة]", "صد", "يكصد"),
                either("اربع[ةه]?عشر[ةه]?", "چهارده"),
            ),
        ),
    }
    for n in pats:
        pats[n] = re.compile(pats[n])
    for n, s in [
        (1073, "ألف وثلاثة وسبعون"),
        (1073, "هزار و هفتاد و سه"),
        (1031, "هزار و سی و یک"),
        (1114, "الف و مائة و اربعة عشر"),
    ]:
        assert pats[n].fullmatch(letters(normalize(s))), (n, s)
    tests = defaultdict(list)
    totals = Counter()
    for k, n, raw in all_original(Path(folder)):
        totals[k[:2]] += 1
        text = letters(normalize(raw))
        for x in set(raw_digits(raw)) & pats.keys():
            tests[str(x) + "-digits"].append([k, n])
        if "لف" in text or "هزار" in text:
            for x, p in pats.items():
                if p.search(text):
                    tests[str(x) + "-words"].append([k, n])
    return dict(extent=totals, hits=tests)


def four(path):
    checks = [
        "لله ملكوت ملك السموات والارض له العظمه",
        "هو الرحمن هو الرحيم هو الابهي هو البهي",
        "سبحانك اللهم يا الهي اسئلك باسمك الذي به تجليت",
        "يا حافظ يا حافظ يا ناصر يا ناصر",
    ]
    out = {}
    for k, g in groupby(cache(path), key=lambda r: r[0]):
        if k not in [PIN, "BH11677", "BH00197", "BH04458", "BH00831"]:
            continue
        words = " ".join(t for _, _, t in g).replace("ة", "ه").split()
        body = "".join(words)
        hits = []
        for j, w in enumerate(checks, 1):
            for a, b in occurrences(body, letters(w)):
                if j == 3:
                    # Include only the next 30 normalized tokens after the formula.
                    ends = 0
                    for ii, word in enumerate(words):
                        ends += len(word)
                        if ends >= b:
                            break
                    if "بكلالاسماء" not in "".join(words[ii + 1 : ii + 31]):
                        continue
                hits.append([j, a + 1, b])
        out[k] = hits
    return out


def main(path, ab, folder, out):
    rec = get_record(path)
    names = rec[6].split()[1::2]
    assert len(names) == 19 and rec[6].split()[::2] == ["هو"] * 19
    for n, t in enumerate(ROWS, 8):
        assert len(letters(t)) == 19 and rec[n].split() == list(letters(t)) + t.split()
    queries = {f"r{j}": letters(t) for j, t in enumerate(ROWS, 6)}
    queries.update(
        r67=queries["r6"] + queries["r7"],
        r78=queries["r7"] + queries["r8"],
        r678="".join(queries.values()),
        caption=letters(rec[3]),
        rim=letters(rec[5]),
        names=letters(rec[6]),
        bare="".join(names),
        invocation="هو" + "".join(TITLES),
    )
    data = {
        "counts": [
            [n, len(t.split()), len(letters(t)), num(t)] for n, t in rec.items()
        ],
        "with_and_without_huwa": [[num("هو" + t), num(t)] for t in names],
        "invocation": [[num("هو" + t), num(t)] for t in TITLES],
        "four": four(path),
    }
    for kind in ("BB", "BH", "AB"):
        it = cache(ab, True) if kind == "AB" else cache(path)
        data[kind] = panel(
            ((k, n, t) for k, n, t in it if k.startswith(kind)),
            queries,
            {"bare": names, "huwa": ["هو" + w for w in names]},
        )
    data["numerals"] = numerals(folder)
    save(Path(out) / "rows.json", data)


if __name__ == "__main__":
    main(*sys.argv[1:])
