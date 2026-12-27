"""Do references to titles identify a chapter of the Qur'an?
python3 -B research/formula-readings/tens.py RAW QURAN_JSON SIMPLE_CLEAN OUT
Word coordinates count from 1. There is no text appended from the Berlin ending.
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from moon import value
from moon_limits import source
from numeral_advice import alphabet, records, write
from wall import EXCLUDED, distance, families, same, translated
from whole_phrase import changes

STEMS = {
    "prayer": "دعاء",
    "ranks": "مراتب",
    "sura": "سورة",
    "sermon": "خطبة",
    "tablet": "لوح",
    "book": "كتاب",
}
PAT = {
    "prayer": "دعا[ءيا]?",
    "ranks": "مراتب",
    "sura": "سور[ةه]",
    "sermon": "خطب[ةه]",
    "tablet": "لوح",
    "book": "كتاب",
}
# Prefixes attach to the governing noun only. Keep the orthographic variant of its stem.
L = {k: re.compile("([وف]?[لبك]?)(" + r + ")") for k, r in PAT.items()}
RIGHTS = ("word", "no_article", "label_plus_word", "stem_plus_word")
A = "العشرات"


def labels(x):
    for k, v in L.items():
        m = v.fullmatch(x)
        if m:
            return k, m[1], m[2]
    return None


def hits(d):
    a = defaultdict(int)
    for (j, n), words in d.items():
        a[j] += value("".join(words))
    return dict(a)


def run(r, j, s, o):
    o.mkdir(exist_ok=True, parents=True)
    editions = source(j, s)
    q = translated(editions["json"])
    u, v = map(hits, (editions["json"], editions["simple"]))
    targets = {x: k for k, x in u.items() if v[k] == x}
    assert len(targets) == sum(v[k] == x for k, x in u.items()) and targets[1002] == 112
    print("identical chapter values", sorted(targets.items()))
    val, t = alphabet(r)
    tags = {i: labels(x) for i, x in enumerate(t)}
    label = {i: z for i, z in tags.items() if z}
    pointer = {i for i, x in enumerate(t) if re.fullmatch("[وف]?اليه", x)}
    q112 = [w for (k, n), w in q.items() if k == 112 and len(w) >= 4]
    in_json = set(u.values())
    group = families(r)
    stop = {group[f] for p, f, l, b, w in records(r, ("BB", "BH")) if p in EXCLUDED}
    pool = defaultdict(Counter)
    works = defaultdict(set)
    fam = defaultdict(set)
    count = Counter()
    form = []
    all_same = Counter()
    spells = []
    joint = []
    cue = []
    follows = []
    title = []
    for p, f, l, b, h in records(r, ("BB", "BH")):
        a = p[:2]
        g = group[f]
        excluded = int(g in stop)
        w = tuple(t[x] for x in h)
        counts = Counter(h)
        for x, n in counts.items():
            if val[x] == 1002:
                pool[a][x] += n
                works[a, x].add(p)
                fam[a, x].add(g)
            if val[x] >= 0:
                all_same[a, 0] += n
                if val[x] in targets:
                    all_same[a, 1] += n
                if val[x] in in_json:
                    all_same[a, 2] += n
        if p == "BB00289":
            for join in (0, 1):
                joined, index = changes(w, b, join)
                for z, word in enumerate(joined):
                    if word in ("ضرب", "طرب", A, "بسور", "اليوم", "الدعاء"):
                        spells.append((p, join, z + 1, index[z] + 1, word, value(word)))
        if not any(x in label for x in counts):
            continue
        at = {i: label[x] for i, x in enumerate(h) if x in label and i + 1 < len(h)}
        prayers = [i for i, z in at.items() if z[0] == "prayer"]
        named = [i for i, z in at.items() if z[0] == "sura" and w[i + 1] == "التوحيد"]
        if prayers:
            verses = sorted((i, len(z)) for z in q112 for i in same(w, z))
            refs = [(i, 2, "name") for i in named] + [(i, n, "verse") for i, n in verses]
            if named or verses:
                for i, x in enumerate(h[:-1]):
                    if x not in pointer or w[i + 1] not in ("الاشارة", "الاشاره"):
                        continue
                    earlier = [(i - (k + m), k, tag) for k, m, tag in refs if 0 <= i - k - m <= 25]
                    later = [k for k in prayers if 0 <= k - (i + 2) <= 25]
                    if not earlier or not later:
                        continue
                    _, from_, what = min(earlier)
                    z = later[0]
                    cue.append(
                        [
                            p,
                            f,
                            g,
                            excluded,
                            bisect_right(b, i) + 1,
                            from_ + 1,
                            what,
                            i + 1,
                            z + 1,
                            w[z + 1],
                            val[h[z + 1]],
                            int(val[h[z + 1]] == 1002),
                        ]
                    )
            for i in prayers:
                if w[i + 1] != A:
                    continue
                diff, k, typ = min(
                    ((distance(i, 2, k, n), k, typ) for k, n, typ in refs), default=(-1, -1, "none")
                )
                joint.append(
                    [p, f, g, excluded, bisect_right(b, i) + 1, i + 1, w[i], diff, k + 1, typ]
                )
        for i, (k, pre, stem) in at.items():
            j = i + 1
            x, y = h[i], h[j]
            if val[y] < 0:
                continue
            # Do not ignore intervening independent waw or permit manual skipping.
            word = w[j]
            a0, an = val[x], val[y]
            m = (an, an - 31 if word.startswith("ال") else an, a0 + an, value(stem) + an)
            matches = tuple(targets.get(e, 0) for e in m)
            rows = [a, p, f, g, excluded, bisect_right(b, i) + 1, i + 1, int(j in b), k, w[i], word]
            if p == "BB00289" or any(matches) or abs(an - 1002) <= 5:
                title.append([*rows, *m, *matches])
            for mode, ok in (("bare", w[i] == STEMS[k]), ("expanded", True)):
                if not ok:
                    continue
                for sample in ("all", "other") if not excluded else ("all",):
                    for way, mv, match in zip(RIGHTS, m, matches):
                        key = a, k, mode, sample, way
                        # Aggregate so the exported table carries no context strings.
                        for sel, keep in [
                            ("events", True),
                            ("hit", bool(match)),
                            ("Unity", match == 112),
                            ("near", 0 < abs(mv - 1002) <= 5),
                        ]:
                            if keep:
                                full = (*key, sel)
                                count[full] += 1
                                works[full].add(p)
                                fam[full].add(g)
                                fam[full, "forms"].add(y)
            if matches[0]:
                c = matches[0]
                window = w[j + 1 : j + 101]
                vs = [
                    (di + 1 + j + 1, n)
                    for (ch, n), vrs in q.items()
                    if ch == c and len(vrs) >= 4
                    for di in same(window, vrs)
                ]
                seen = [z + 1 for z in named if j < z and z + 1 <= j + 100] if c == 112 else []
                follows.append(
                    [
                        *rows,
                        an,
                        c,
                        len(window),
                        " ".join(str(pos) + "." + str(verse) for pos, verse in sorted(vs)),
                        " ".join(map(str, seen)),
                    ]
                )
    for p, xs in sorted(pool.items()):
        for i, n in sorted(xs.items(), key=lambda z: (-z[1], t[z[0]])):
            form.append([p, t[i], n, len(works[p, i]), len(fam[p, i])])
        print(
            p,
            "types",
            len(xs),
            "tokens",
            sum(xs.values()),
            "works",
            len(set().union(*(works[p, i] for i in xs))),
            "families",
            len(set().union(*(fam[p, i] for i in xs))),
        )
        print(p, "all counts / common / JSON", *[all_same[p, k] for k in range(3)])
    write(
        o,
        "tens-background",
        "panel countable matched_both matched_json forms_1002 tokens_1002 works_1002 families_1002",
        (
            [
                p,
                *[all_same[p, k] for k in range(3)],
                len(xs),
                sum(xs.values()),
                len(set().union(*(works[p, i] for i in xs))),
                len(set().union(*(fam[p, i] for i in xs))),
            ]
            for p, xs in sorted(pool.items())
        ),
    )
    write(o, "tens-forms", "panel spelling tokens works families", form)
    write(o, "tens-letter", "work join_waw position raw_position word value", spells)
    write(
        o,
        "tens-cue",
        "work family merged excluded paragraph chapter_at form pointer prayer title value success",
        cue,
    )
    write(
        o,
        "tens-joint",
        "work family merged excluded paragraph prayer label nearest_gap nearest_at closest",
        joint,
    )
    first = "panel work family merged excluded paragraph label_at paragraph_end group label word"
    write(
        o,
        "tens-positions",
        first
        + " word_value no_article with_label with_stem chapter_plain chapter_no_article chapter_with_label chapter_with_stem",
        title,
    )
    write(o, "tens-next", first + " value chapter available verse_places chapter_title", follows)
    summary = []
    for key in sorted({r[:-1] for r in count}):
        row = list(key)
        for sel in ["events", "hit", "Unity", "near"]:
            full = (*key, sel)
            row.extend([count[full], len(works[full]), len(fam[full]), len(fam[full, "forms"])])
        summary.append(row)
    write(
        o,
        "tens-counts",
        "panel group match sample treatment "
        + " ".join(
            z + "_" + y
            for z in ["all", "exact", "unity", "near"]
            for y in ["events", "works", "families", "types"]
        ),
        summary,
    )
    print("cues", len(cue), "both", len(joint), "next", len(follows))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
