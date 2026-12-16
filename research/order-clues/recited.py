"""Search every original-language paragraph for matches and Qur'an-boundary extensions."""

from collections import Counter, defaultdict
import re, sys, json
from pathlib import Path
from circle_text import quran, printlist, ALT, PLATES, joined, conjunctions
from cells import normalized_source
from stage import normalize
from number_words import all_original, raw_digits, H, TY, SIX as sixnumber, both

n836 = re.compile(
    both("(?:ثمان[يي]?[ةاه]?" + H + "|هشتصد|هشصد)", "(?:" + both(sixnumber, TY) + "|سي(?:و)?شش)")
)
for s in [
    "ثمان مئة وستة وثلاثون",
    "ثمانمائة وست وثلاثين",
    "ستة و ثلثون و ثمان مايه",
    "هشتصد و سی و شش",
]:
    assert n836.fullmatch(joined(normalize(s))), s


def unpointed(s):
    return s.translate(str.maketrans({"ؤ": "و", "ئ": "ي", "ة": "ه"}))


def contexts(q):
    # Match only whole words. Allow a conjunction at a word boundary, not arbitrary clipped stems.
    out = defaultdict(list)
    for k, w in q.items():
        words = [unpointed(t) for t in w]
        for n in range(2, 7):
            for j in range(len(w) - n + 1):
                part = " ".join(words[j : j + n])
                key = part.removeprefix("و")
                out[key].append(
                    [
                        k,
                        j + 1,
                        words[j - 1] if j > 0 else None,
                        words[j + n] if j + n < len(w) else None,
                    ]
                )
    return out


def patterns(base, src):
    patterns = defaultdict(dict)
    for cat, group in [("PI", base), ("reference", src), ("alt", ALT), ("plate", PLATES)]:
        for i, t in group.items():
            key = str(i) if cat != "plate" else "p" + str(i)
            if cat == "plate" and i in (1, 9, 15):
                continue
            patterns[key].setdefault(unpointed(t).removeprefix("و"), []).append(cat)
    # Allow the alternative verb spelling in short reading and common orthography of three album labels.
    for key, t in {
        "15": "فرحين بما اتاهم من فضله",
        "p10": "هنالك الولاية لله الحق",
        "p11": "الملك يومئذ الحق للرحمن",
        "p12": "لله ملك السماوات والارض",
    }.items():
        patterns[key].setdefault(unpointed(t), []).append("extra")
    return patterns


def scan(folder, cache, simple, proof):
    q = quran(simple, "simple")
    src = normalized_source(q)
    base = printlist(cache)
    pattern = patterns(base, src)
    qcontexts = contexts(q)
    refs = defaultdict(list)
    tests = {}
    for key, ls in pattern.items():
        for part, cats in ls.items():
            assert part not in tests
            tests[part] = key, cats
            refs[key].extend(qcontexts[part])
    words_re = re.compile(
        r"(?=(?<!\S)(و?)(" + ("|".join(sorted(tests, key=lambda x: (-len(x), x)))) + r")(?!\S))"
    )
    units = Counter()
    hits = defaultdict(list)
    parts = defaultdict(lambda: defaultdict(list))
    candidates = defaultdict(list)
    pair = defaultdict(list)
    fixed19 = {str(i) for i, x in {**base, **ALT}.items() if len(joined(x)) == 19}
    for k, i, r in all_original(folder):
        a = k[:2]
        units[a] += 1
        orig = normalize(r)
        x = joined(orig)
        if ("ثمان" in x or "هش" in x) and n836.search(x):
            candidates["words"].append([k, i])
            m = n836.search(x)
            if proof:
                print("836", k, i, x[max(0, m.start() - 50) : m.end() + 50], file=proof)
        if re.search(r"\d", r) and 836 in raw_digits(r):
            candidates["digits"].append([k, i])
            if proof:
                print("836", k, i, " ".join(re.findall(r".{0,38}\d.{0,36}", r)), file=proof)
        for j in (2, 5):
            if joined(base[j]) in x:
                pair[k].append([j, i])
        t = conjunctions(orig)
        s = unpointed(t)
        for m in words_re.finditer(s):
            key, cats = tests[m[2]]
            start, end = m.start(1), m.end(2)
            old = t[start:end]
            prev = s[:start].rstrip().rsplit(" ", 1)[-1]
            next_ = s[end:].lstrip().split(" ", 1)[0]
            left = any(row[2] == prev for row in refs[key])
            right = any(row[3] == next_ for row in refs[key])
            as_PI = key.isdigit() and old == base[int(key)]
            as_ref = key.isdigit() and old == src[int(key)]
            is19 = len(joined(old)) == 19
            item = [
                key,
                k,
                i,
                s[:start].count(" ") + 1,
                as_PI,
                as_ref,
                is19,
                left,
                right,
                bool(m[1]),
                cats,
            ]
            hits[a].append(item)
            if key in fixed19 and (
                as_PI or "reference" in cats or "alt" in cats or "extra" in cats
            ):
                parts[k][i].append([int(key), item[3]])
            if proof:
                print(
                    "match",
                    key,
                    k,
                    i,
                    old,
                    "|",
                    t[max(0, start - 32) : start],
                    "/",
                    t[end : end + 32],
                    file=proof,
                )
    overlap = {k: v for k, v in pair.items() if {t[0] for t in v} == {2, 5}}
    several = {}
    for k, bypara in parts.items():
        order = [(j, i, p) for i, items in bypara.items() for j, p in items]
        if len(set(v[0] for v in order)) >= 2:
            several[k] = order

    def counts(ls):
        return dict(
            hits=len(ls),
            works=len({x[1] for x in ls}),
            PI=sum(x[4] for x in ls),
            reference=sum(x[5] for x in ls),
            nineteen=sum(x[6] for x in ls),
            continuations=sum(x[7] or x[8] for x in ls),
            nineteen_isolated=sum(x[6] and not (x[7] or x[8]) for x in ls),
        )

    summary = {}
    for a, x in sorted(hits.items()):
        outside = [t for t in x if t[1] != "BB00032"]
        summary[a] = {i: counts([t for t in outside if t[0] == i]) for i in pattern}
        summary[a]["eligible"] = counts([t for t in outside if t[0] in fixed19])
    return dict(
        coverage=units,
        expressions_836=candidates,
        joined_both=overlap,
        multiple=several,
        summary=summary,
        fields="item pin para token PI_exact source_exact length19 left_Q right_Q leading_waw possible_forms".split(),
        hits=hits,
    )


if __name__ == "__main__":
    proof = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
    result = scan(Path(sys.argv[1]), sys.argv[2], sys.argv[3], proof)
    if proof:
        proof.close()
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
