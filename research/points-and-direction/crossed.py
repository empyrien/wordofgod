"""Can the Báb's two equations predict literal, reciprocal clauses?"""

from collections import Counter, defaultdict
from itertools import combinations
import re
import sys
from directions import DOT, cue
from voice import all_works, head
from sources import table, save
from forecast import brl

# Roles 1–4 are exactly the four names in Q 57:3. Literal spelling
# is enforced separately. These are search strings, not glosses.
TAGS = [
    "اول",
    "اخر",
    "ظاهر",
    "باطن",
    "بدء بدءا بدا بداء",
    "عود رجوع",
    "ختم نهايه نهاية",
    "نفي",
    "اثبات",
]
LABELS = {}
for i, terms in enumerate(TAGS, 1):
    for t in terms.split():
        for prefix in ("", "و", "ف"):
            for ending in (
                "",
                "ه",
                "ها",
                "ك",
                "ي",
                "نا",
                "كم",
                "هم",
                "هن",
                "هما",
                "كما",
                "ش",
                "شان",
                "مان",
                "تان",
                "ا",
            ):
                LABELS[prefix + t + ending] = (str(i), ending)
            LABELS[prefix + "ال" + t] = (str(i), "ال")
CROSSES = ["".join(p) for p in combinations("1234", 2)] + ["56", "57", "89"]
PRIMARY = {"12", "34"}
INVERT = re.compile(
    r"^[وف]?[بكل]?(?:ال|ل)?(?:عكس|معكوس|برعكس|بعكس|وارونه|مقلوب)(?:ا|ه|ها|هم|ك|ش|ة|ي)?$"
)
ONE = re.compile(
    r"^[وف]?[بكل]?(?:ال|ل)?(?:واحد|واحده|واحدة|واحدا|احدية|احديه|وحدت|وحدة|وحده|توحيد|يكي|يك)(?:ه|ك|ها|ي|ش|هم)?$"
)
LITERAL = re.compile(r"^[وفب]?(?:ال)?(?:واحد|واحده|واحدة|واحدا|يك|يكي)$")
TECH = re.compile("هندس|رقوم|رقم|ابجد|حساب|تعداد|اعداد|عدد|حرف|حروف")
SELF = re.compile("نفسك|انفسكم|درون|خودت")
STRICT = re.compile(r"^[وف]?بالعكس$")
WORD = re.compile("اول|اخر|ظاهر|باطن|بدء|العود|ختم")
ONE_OFF = re.compile(
    "نقط|نقاط|هندس|رقوم|رقم|ابجد|حساب|تعداد|اعداد|عدد|حرف|حروف|واحد|احدي|وحد|توحيد|يك|نفسك|انفسكم|درون|خودت"
)


def flags(seg):
    d = Counter()
    for w in seg:
        if ONE_OFF.search(w):
            d["point"] += bool(DOT.fullmatch(w))
            d["one"] += bool(ONE.fullmatch(w))
            d["literal"] += bool(LITERAL.fullmatch(w))
            d["tech"] += bool(TECH.search(w))
            d["geometry"] += bool(re.search("هندس|رقوم|رقم|ابجد", w))
            d["self"] += bool(SELF.search(w))
        if t := cue(w):
            d[t[0]] += 1
    return [d[k] for k in "point one literal tech geometry self A D R".split()]


def marks(x):
    w = x.w
    for i, t in enumerate(w):
        if not (
            INVERT.fullmatch(t)
            or (t in ("قلب", "وقلب", "فقلب") and w[i + 1 : i + 2] in (["ترتيب"], ["الترتيب"]))
        ):
            continue
        groups = []
        for block in (w[max(0, i - 80) : i], w[i + 1 : i + 81]):
            groups.extend((*flags(block), sum(bool(WORD.search(t)) for t in block)))
        yield [x.key, x.loc(i), t, int(bool(STRICT.fullmatch(t))), *groups]


def fixed(x, counts):
    # Iterate on the ONE central conjunction. No words skipped.
    w = x.w
    for i in range(2, len(w)):
        token = w[i]
        if token[0] != "و":
            continue
        sep = int(token == "و")
        j = i + sep
        a, b = w[i - 2], w[i - 1]
        if len(a) < 3 or len(b) < 3:
            continue
        u = (w[j] if j < len(w) else "") if sep else token[1:]
        v = w[j + 1] if j + 1 < len(w) else ""
        if not u:
            continue
        for mode, f in (("exact", a), ("waw", head(a))):
            if len(f) < 3:
                continue
            if f == b:
                shape = "AABB" if len(u) >= 3 and u == v and u != f else "AAxx"
            else:
                shape = "ABBA" if (b, f) == (u, v) else "ABAB" if (f, b) == (u, v) else "ABxx"
            counts[x.author + "/" + mode + "/" + str(sep)][shape] += 1
            if shape in ("ABBA", "ABAB", "AABB"):
                yield [x.key, x.loc(i - 2), mode, sep, shape, f, b, u, v]


def close(w, left, right):
    return right - left <= 13


def doubles(x):
    w = x.w
    tags = [(i, *LABELS[t]) for i, t in enumerate(w) if t in LABELS]
    for pair in CROSSES:
        sites = [r for r in tags if r[1] in pair]
        for k, (i, a, s) in enumerate(sites[:-1]):
            j, b, t = sites[k + 1]
            if a == b or not close(w, i, j):
                continue
            ps = [i, j]
            seq = a + b
            matched = s == t
            for q, h, m in sites[k + 2 : k + 4]:
                if not close(w, ps[-1], q) or q - i >= 40:
                    break
                ps.append(q)
                seq += h
            order = (
                "cross"
                if seq == a + b + b + a
                else "repeat"
                if seq == a + b + a + b
                else "pivot"
                if seq[:3] == a + b + a
                else "-"
            )
            exact = False
            if matched and order == "cross" and j == i + 1 and ps[3] == ps[2] + 1:
                u, v = ps[2:]
                middle = (
                    u == j + 2
                    and w[j + 1] == "و"
                    and w[u] == w[j]
                    or u == j + 1
                    and w[u] == "و" + w[j]
                )
                exact = middle and w[v] == head(w[i])
            # The preceding screen is computed irrespective of how it ends.
            before = []
            if matched and pair in PRIMARY:
                for size in (40, 100):
                    before.extend(flags(w[max(0, i - size) : i]))
            else:
                before = [""] * 18
            yield [
                x.key,
                pair,
                x.refs(ps),
                seq,
                order,
                int(matched),
                int(exact),
                " ".join(w[q] for q in ps),
                *before,
            ]


def main(path, extra, simple, early, volumes):
    all_pairs, explicit, converses, inside, links = [], [], [], [], []
    counts = defaultdict(Counter)
    bb = defaultdict(set)
    for x in all_works(path, extra, simple, early):
        if x.author in ("BH", "BB"):
            converses.extend(marks(x))
        for r in fixed(x, counts):
            if r[4] == "ABBA":
                explicit.append(r)
                if x.author == "BB" and r[2] == "waw":
                    bb[tuple(r[5:7])].add(x.key)
        found = list(doubles(x))
        all_pairs.extend(found)
        offset = (
            {x.loc(i): i for i in range(len(x.w))}
            if any(r[4] == "cross" and r[1] in PRIMARY for r in found)
            else {}
        )
        if offset:
            for f in found:
                if f[4] != "cross" or f[1] != "12":
                    continue
                for g in found:
                    if g[4] != "cross" or g[1] != "34":
                        continue
                    loc = [offset[k] for k in (f[2] + " " + g[2]).split()]
                    if max(loc) - min(loc) < 100:
                        links.append([x.key, f[2], g[2], f[3], g[3], f[6], g[6]])
    for x in brl(volumes):
        for r in doubles(x):
            if r[4] == "cross":
                inside.append(r)
    rules = {pair for pair, ids in bb.items() if len(ids) >= 2}
    transfer = []
    for x in all_works(path, None, simple, early):
        if x.author not in ("BB", "BH"):
            break
        if not rules:
            break
        w = x.w
        for i in range(len(w) - 2):
            a, b = head(w[i]), w[i + 1]
            if (a, b) not in rules or w[i + 2][0] != "و":
                continue
            j = i + 2 + int(w[i + 2] == "و")
            ok = j + 1 < len(w) and w[j + 1] == a and (w[j] if j == i + 3 else w[j][1:]) == b
            transfer.append((x.key, x.loc(i), a, b, int(ok)))
    cols = "point one literal tech geometry self A D R".split()
    cov = " ".join(k + str(n) for n in (40, 100) for k in cols)
    headers = "id pair positions sequence shape matched exact words " + cov
    table("opposites.csv", headers, all_pairs)
    table("official-opposites.csv", headers, inside)
    table("both.csv", "id first outer seq1 seq2 exact1 exact2", links)
    table("literal.csv", "id pos mode detached form a b c d", explicit)
    table(
        "converse.csv",
        "id pos word narrow "
        + " ".join(k + "_" + s for s in ("before", "after") for k in cols + ["title"]),
        converses,
    )
    table("both-authors.csv", "id pos a b exact", transfer)
    save("crossed.json", dict(counts=counts, bb_leads={" ".join(k): sorted(bb[k]) for k in rules}))
    print(
        len(explicit),
        len(all_pairs),
        len(inside),
        len(converses),
        len(links),
        len(rules),
        len(transfer),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
