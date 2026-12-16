"""Control the observed width for grammar, shifted cuts and the order of the two lists."""

from collections import Counter, defaultdict
from math import factorial
from hashlib import sha256
import sys
from verbs import rows, value
from positions import val
from number_lookup import write

MONTHS = "بهاء جلال جمال عظمة نور رحمة كلمات كمال اسماء عزة مشية علم قدرة قول مسائل شرف سلطان ملك علاء".split()
BOOK = ("هذا", "كتاب", "الله", "فيه")
A = "تسبحون وتحمدون توحدون وتشكرون تقدسون وتكبرون تعظمون وتعززون تسجدون وتعبدون تقنتون وتخشعون".split()
CLAUSES = [("او", *A[i : i + 2], "الله") for i in range(0, 12, 2)]
# Shared roots are compared by first or by last occurrence.
# The following short labels are editorial alignments, with close duplicates explicitly kept.
ORDER1 = "ذكر سبح حمد وحد شكر قدس كبر عظم عزز سجد عبد قنت خشع خضع".split()
ORDER2 = "درك ذكر ثني عرف وحد نعت وصف سجد قدس وحد كبر عظم عزز شهد عرف عبد سجد قنت خضع خشع".split()


def sequence(u, v, last=False):
    common = set(u) & set(v)

    def arrange(t):
        z = [w for w in t if w in common]
        return list(dict.fromkeys(z[::-1]))[::-1] if last else list(dict.fromkeys(z))

    a, b = arrange(u), arrange(v)
    n = len(a)
    d = sum(b.index(s) > b.index(t) for i, s in enumerate(a) for t in a[i + 1 :])
    # Distribution of inversion counts in permutations of distinct labels.
    hist = [1]
    for i in range(1, n + 1):
        out = [0] * (len(hist) + i - 1)
        for k, h in enumerate(hist):
            for j in range(i):
                out[j + k] += h
        hist = out
    assert sum(hist) == factorial(n)
    return dict(
        n=n,
        first=a,
        second=b,
        inv=d,
        all=n * (n - 1) // 2,
        weak_tail=sum(hist[: d + 1]),
        orders=sum(hist),
    )


def editorial():
    variants = {
        "PI": [
            [x for j, x in enumerate(ORDER1) if j != 4],
            [x for i, x in enumerate(ORDER2) if i != 1],
        ],
        "Jaza": [ORDER1, [x for i, x in enumerate(ORDER2) if i != 9]],
        "MiscA": [ORDER1, ORDER2],
        "MKI4500": [ORDER1, ORDER2],
        "MKI4517": [ORDER1, [x for i, x in enumerate(ORDER2) if i != 4]],
    }
    variants["PI"][0].insert(4, "كبر")
    score = {}
    for key, (a, b) in variants.items():
        score[key] = dict(
            clauses=len(b), regular=len(b) - 1, first=sequence(a, b), last=sequence(a, b, True)
        )
    forms = []
    for clause in CLAUSES:
        letters = "".join(clause)
        assert len(letters) == 19
        forms.append(dict(width=len(letters), values=list(map(val, clause)), total=val(letters)))
    return dict(groups=forms, delta=val("وتشكرون") - val("وتكبرون"), alignment=score)


def norm(t):
    return t.replace("ة", "ه")


def slot(w, k, i, allslots):
    for j in range(len(w) - 4):
        if w[j : j + 4] == BOOK:
            allslots[k].append([i, j + 1, w[j + 4]])


def analyze_book(slots):
    book = slots["BB00004"]
    opening = [s for s in book if 565 <= s[0] <= 567]
    seen = [s for s in book if 570 <= s[0] < 590]
    later = [s for s in book if s[0] >= 590]
    checks = {}
    for key, xx in [
        ("calendar", MONTHS[8:]),
        ("swapped", MONTHS[8:11] + [MONTHS[12], MONTHS[11]] + MONTHS[13:]),
    ]:
        checks[key] = dict(calls=xx, right=sum(norm(r[2]) == norm(a) for r, a in zip(seen, xx)))
    return dict(
        opening=opening,
        continuation=seen,
        later=later,
        checks=checks,
        by_work={k: len(v) for k, v in sorted(slots.items())},
        other_slots=sum(len(v) for k, v in slots.items() if k != "BB00004"),
    )


def widths(w):
    sizes = list(map(len, w))
    lengths = [sum(sizes[j : j + 4]) for j in range(len(w) - 3)]
    for i in range(len(lengths) - 16):
        a = lengths[i]
        if not 16 <= a <= 22:
            continue
        if i >= 4 and lengths[i - 4] == a:
            continue
        if (
            a != lengths[i + 4]
            or a != lengths[i + 8]
            or a != lengths[i + 12]
            or a != lengths[i + 16]
        ):
            continue
        j = i + 20
        while j < len(lengths) and lengths[j] == a:
            j += 4
        yield i, j, a


def get_regions(k, i, w):
    rows = []
    for start, end, a in widths(w):
        g = [w[j : j + 4] for j in range(start, end, 4)]
        b = [tuple(map(len, r)) for r in g]
        copies = len(set(b)) == 1
        same_words = [j + 1 for j in range(4) if len({t[j] for t in g}) == 1]
        balances = [
            j + 1
            for j, (x, y) in enumerate(zip(g, g[1:]))
            if min(val("".join(x)), val("".join(y))) > 0 and value(x, y)
        ]
        sig = sha256(" ".join(w[start:end]).encode()).hexdigest()[:18]
        rows.append([a, start + 1, end, len(g), len(set(g)), copies, same_words, balances, sig])
    out = []
    for a in range(16, 23):
        end = 0
        for x in rows:
            if x[0] != a:
                continue
            if x[1] > end:
                out.append([k, i, a, []])
                end = 0
            out[-1][3].append(x[1:])
            end = max(x[2], end)
    return out


def describe(regions):
    out = {}
    for n in range(16, 23):
        z = [r for r in regions if r[2] == n]
        allruns = [u for *_, rr in z for u in rr]
        out[n] = dict(
            regions=len(z),
            records=len(set(k for k, *_ in z)),
            phases=len(allruns),
            same_widths=sum(any(v[4] for v in rr) for *_, rr in z),
            distinct_five=sum(any(v[3] >= 5 for v in rr) for *_, rr in z),
            all_same=sum(all(v[3] == 1 for v in rr) for *_, rr in z),
            maximum=max([0] + [v[2] for v in allruns]),
            with_rule=sum(any(v[6] for v in rr) for *_, rr in z),
        )
    return out


def surface(s):
    # only here a conjunction and article can be removed
    if s.startswith("و"):
        s = s[1:]
    return s[2:] if s.startswith("ال") else s


def pairs(w, broad):
    z = [surface(t) for t in w] if broad else w
    a = [j for j, w in enumerate(z) if w == "اوهام"]
    b = [j for j, w in enumerate(z) if w == "ظنون"]
    for i in a:
        for j in b:
            if abs(i - j) > 8:
                continue
            hits = [
                t + 1
                for t in range(max(0, min(i, j) - 8), min(len(w), max(i, j) + 9))
                if "منع" in w[t]
            ]
            yield [i + 1, j + 1, hits]


def illusion_table(r):
    return dict(
        n=len(r),
        with_ban=sum(bool(t[-1]) for t in r),
        paragraphs=len(set((k, i) for k, i, *_ in r)),
        records=len(set(t[0] for t in r)),
        with_ban_records=len(set(t[0] for t in r if t[-1])),
        examples=[t for t in r if t[0] in ("BH00037", "BH00018")],
        matches=r,
    )


def verbs(w, k, i):
    z = []
    for j in range(len(w)):
        x = w[j]
        if x.startswith("وت"):
            x = x[1:]
        if len(x) == 6 and x.startswith("ت") and x.endswith("ون"):
            z.append((j, x))
    for j in range(len(z) - 6):
        # Maximal runs of matching six-letter verbs separated by up to two words.
        if j and z[j][0] - z[j - 1][0] <= 3:
            continue
        end = j + 1
        while end < len(z) and z[end][0] - z[end - 1][0] <= 3:
            end += 1
        n = end - j
        if n < 7:
            continue
        u = [x for _, x in z[j:end]]
        bigrams = Counter(zip(u, u[1:]))
        scores = [bigrams[a, b[1:]] for _, a, b, _ in CLAUSES] + [bigrams["توحدون", "تكبرون"]]
        yield [k, i, z[j][0] + 1, n, scores]


def run(paths):
    slots = defaultdict(list)
    groups = defaultdict(list)
    previews = defaultdict(list)
    roots = defaultdict(list)
    for _, k, i, w in rows(*paths):
        c = k[:2]
        if "فيه" in w:
            slot(w, k, i, slots)
        if len(w) >= 20:
            groups[c].extend(get_regions(k, i, w))
        if c == "BH" and any("اوهام" in t for t in w):
            for tag, broad in [("plain", False), ("fold", True)]:
                previews[tag].extend([k, i, *row] for row in pairs(w, broad))
        if len(w) >= 7:
            roots[c].extend(verbs(w, k, i))
    runs = {}
    for c, places in roots.items():
        runs[c] = {}
        for name, items in [("7_to_10", [t for t in places if t[3] <= 10]), ("all", places)]:
            eligible = [t for t in items if t[:2] != ["BB00004", 568]]
            runs[c][name] = dict(
                n=len(eligible),
                pair_counts=[sum(t[-1][j] for t in eligible) for j in range(7)],
                hits=[t for t in eligible if sum(t[-1])],
                inventory=[t for t in items if t[:2] == ["BB00004", 568]],
            )
    return dict(
        manual=editorial(),
        book=analyze_book(slots),
        widths={c: describe(g) for c, g in groups.items()},
        columns=[
            "word",
            "end_word",
            "groups",
            "different",
            "widths_equal",
            "fixed_words",
            "rule_at",
            "digest",
        ],
        regions=groups,
        collocations={tag: illusion_table(r) for tag, r in previews.items()},
        verbs=runs,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
