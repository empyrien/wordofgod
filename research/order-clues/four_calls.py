"""Call exact words and positions from two matching forms. Discovery records form separate rows."""

from collections import Counter, defaultdict
from itertools import combinations
import re, sys
from verbs import rows
from number_lookup import write

ROOTS = ("سبح", "قدس", "وحد", "كبر")
PRAISE = "حمد"
FIVE = ROOTS + (PRAISE,)
KNOWN = {"BB00004", "BB00023", "BB00247", "BB00003"}
TERMS = ("ساذج", "كافور", "مجرد", "جوهر")
ORDERS = ((0, 1, 2, 3), (1, 0, 3, 2))
RX = re.compile("|".join(FIVE))
TX = re.compile("سا[ذز]ج|كافور|مجرد|جوهر")
PAIRS = {
    "".join(map(str, q)): tuple(ROOTS[i] for i in q)
    + tuple(s for i, s in enumerate(ROOTS) if i not in q)
    for q in combinations(range(4), 2)
}
PAIRS["praise"] = ROOTS[:1] + (PRAISE,) + ROOTS[2:]
FIELDS = "key row word1 word2 mode pair form1 form2 predicted3 predicted4 pos3 pos4 terms".split()


def category(k):
    return "known" if k in KNOWN else k[:2]


def technical(w):
    out = []
    for j, s in enumerate(w):
        m = TX.search(s)
        if m:
            label = TERMS.index(m.group().replace("سازج", "ساذج"))
            out.append((j, label))
    return out


def prior(j, q, t):
    options = []
    for p in ORDERS:
        # Only earlier or concurrent text used to call. Both nearby terms must be
        # distinct occurrences and in order. Use the nearest such pair.
        for a, r in t:
            if r != p[0] or not j - 12 <= a <= j:
                continue
            for b, s in t:
                if a < b and q - 12 <= b <= q and s == p[1]:
                    options.append((a, b, *p))
    return [list(m) for m in sorted(options, reverse=True)[:1]]


def remove(s):
    return s[1:] if s.startswith("و") and len(s) > 1 and s != "وحد" else s


def process(k, i, w, sites, ambiguous):
    c = category(k)
    t = technical(w)
    by = defaultdict(list)
    for j, s in enumerate(w):
        if not RX.search(s):
            continue
        for mode in ["exact", "strip"]:
            z = s if mode == "exact" else remove(s)
            match = [u for u in FIVE if u in z]
            if not match:
                continue
            if len(match) != 1 or z.count(match[0]) != 1:
                ambiguous[c + "_" + mode] += 1
                continue
            left, right = z.split(match[0])
            by[mode, left, right].append((j, match[0]))
    for (mode, left, right), hits in by.items():
        for b, (j, r) in enumerate(hits):
            for name, (a, y, z, l) in PAIRS.items():
                if a != r:
                    continue
                q = None
                for h in range(b + 1, len(hits)):
                    u, m = hits[h]
                    if u - j > 20:
                        break
                    if m == y:
                        q = u
                        break
                if q is None:
                    continue
                gap = q - j
                ans1, ans2 = w[q].replace(y, z), w[q].replace(y, l)
                sites[c].append(
                    [
                        k,
                        i,
                        j + 1,
                        q + 1,
                        mode,
                        name,
                        w[j],
                        w[q],
                        ans1,
                        ans2,
                        q + gap + 1,
                        q + 2 * gap + 1,
                        prior(j, q, t),
                    ]
                )


def run(paths):
    sites = defaultdict(list)
    ambiguous = Counter()
    for _, k, i, w in rows(*paths):
        process(k, i, w, sites, ambiguous)
    return dict(
        columns=FIELDS,
        terms_indexed_from=0,
        ambiguous=ambiguous,
        n={k: Counter(t[4] + "_" + t[5] for t in r) for k, r in sites.items()},
        sites=sites,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
