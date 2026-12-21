"""How often do freely searchable word sets yield the same calculation?"""

from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import chain, combinations
import sys

from factors import LETTERS, RIVERS
from sources import inv, Path, article, pack, save, scripture, table, works

FOLD = str.maketrans("ةپچژگؤئ", "هبجزكوي")
CODES = LETTERS | {"ء": 0}
KEYS = ("windows", "sum", "ratio", "shared", "disjoint", "sum_first", "ratio_first", "rivers")


@lru_cache(maxsize=None)
def quantity(word, drop):
    t = word.removeprefix("ال") if drop else word
    if not 2 <= len(t) <= 5:
        return None
    s = t.translate(FOLD)
    if not all(c in CODES for c in s):
        return None
    v = sum(CODES[c] for c in s)
    return t, v, v + s.count("ء")


def windows(w):
    """The first in a coordinated run may have waw. Keep the literal
    spelling and a version with one waw removed as separate possibilities.
    Omit no intervening words. The second and later items require waw."""
    history = {}
    for i, token in enumerate(w):
        if i >= 3:
            yield "prose", (i - 3, i - 2, i - 1, i), tuple(w[i - 3 : i + 1])
        if i + 3 < len(w) and token != "و":
            pos, terms, j = [i], [token], i + 1
            while j < len(w) and len(pos) < 4:
                if w[j] == "و" and j + 1 < len(w) and w[j + 1] != "و":
                    j += 1
                    word = w[j]
                elif len(w[j]) >= 2 and w[j].startswith("و"):
                    word = w[j][1:]
                else:
                    break
                pos.append(j)
                terms.append(word)
                j += 1
            if len(pos) == 4:
                yield "joined", tuple(pos), tuple(terms)
                if token.startswith("و") and len(token) >= 3:
                    terms[0] = token[1:]
                    yield "joined", tuple(pos), tuple(terms)
        if i + 1 == len(w):
            continue
        a = article(token)
        q = history.get(a)
        if q is None or i - q[-1] > 12:
            q = history[a] = deque(maxlen=4)
        q.append(i)
        if len(q) == 4:
            yield "parallel", tuple(k + 1 for k in q), tuple(w[k + 1] for k in q)


def properties(v):
    a, b, c, d = v
    total = (
        a + b == 1000
        or a + c == 1000
        or a + d == 1000
        or b + c == 1000
        or b + d == 1000
        or c + d == 1000
    )
    ratio = any(t > 0 and t % 20 == 0 and t // 20 in v for t in v)
    if not (total and ratio):
        return total, ratio, [], []
    links, other = [], []
    sums = [z for z in combinations(range(4), 2) if v[z[0]] + v[z[1]] == 1000]
    for p, q in sums:
        for src, add in ((p, q), (q, p)):
            for k in range(4):
                if k not in (p, q) and v[src] == 20 * v[k] and v[k] > 0:
                    links.append((src, add, k))
        for k, partner in (
            (x, y)
            for x in range(4)
            for y in range(4)
            if x != y and x not in (p, q) and y not in (p, q)
        ):
            if v[k] == 20 * v[partner] and v[partner] > 0:
                other.append((p, q, k, partner))
    return total, ratio, links, other


def compare(collection, extra, simple):
    counts = defaultdict(Counter)
    rows = []
    current = None
    words = {}
    unique = defaultdict(set)
    completed = set()

    def flush():
        for (kind, drop), v in unique.items():
            totals = counts[f"{current}/{kind}/{drop}/sets"]
            totals["windows"] = len(v)
        unique.clear()
        words.clear()
        quantity.cache_clear()
        completed.add(current)

    # PI archives interleave authors. Stream the Báb then the others
    # to avoid keeping millions of keys in memory across corpora.
    first = (
        pack(k, ((i, inv.normalize(s)) for i, s in enumerate(inv.paragraphs(raw), 1)))
        for k, _, raw in inv.records(Path(collection), "BB")
    )
    inputs = chain(
        first,
        (x for x in works(collection, extra) if x.author != "BB"),
        (pack("Q." + ref, [(1, " ".join(w))]) for ref, w in scripture(simple)),
    )
    for x in inputs:
        if current != x.author:
            if current:
                flush()
            current = x.author
            assert current not in completed
        for kind, ps, terms in windows(x.w):
            if any(len(w) < 2 or len(w) > 7 for w in terms):
                continue
            for drop in ("full", "bare"):
                obj = [quantity(t, drop == "bare") for t in terms]
                if None in obj:
                    continue
                vs = tuple(zip(*obj))
                forms = vs[0]
                if len(set(forms)) != 4:
                    continue
                codes = tuple(sorted(words.setdefault(t, len(words)) for t in forms))
                seen = unique[kind, drop]
                first = codes not in seen
                if first:
                    seen.add(codes)
                base = f"{current}/{kind}/{drop}/"
                sums = counts[base + "sets"]
                targets = counts[base + "windows"]
                targets["windows"] += 1
                for ham in (0, 1):
                    v = vs[ham + 1]
                    total, ratio, links, other = properties(v)
                    if first:
                        sums[f"h{ham}_sum"] += int(total)
                        sums[f"h{ham}_ratio"] += int(ratio)
                        sums[f"h{ham}_shared"] += int(bool(links))
                        sums[f"h{ham}_disjoint"] += int(bool(other))
                    targets[f"h{ham}_sum"] += int(total)
                    targets[f"h{ham}_ratio"] += int(ratio)
                    if not (links or other):
                        continue
                    for label, flag in (
                        ("shared", links),
                        ("disjoint", other),
                        ("sum_first", (0, 3, 2) in links),
                        ("ratio_first", (0, 2, 3) in links),
                        ("rivers", set(forms) == set(RIVERS)),
                    ):
                        targets[f"h{ham}_{label}"] += int(bool(flag))

                    def role(sets):
                        return " ".join("".join(str(i + 1) for i in item) for item in sets)

                    rows.append(
                        (
                            x.key,
                            kind,
                            drop,
                            ham,
                            x.refs(ps),
                            " ".join(forms),
                            " ".join(map(str, v)),
                            role(links),
                            role(other),
                            int(set(forms) == set(RIVERS)),
                        )
                    )
    flush()
    table(
        "coincidences.csv", "id frame form hamza positions words values shared disjoint rivers", rows
    )
    for k, v in counts.items():
        for h in (0, 1):
            for m in KEYS[1:5] if k.endswith("sets") else KEYS[1:]:
                v.setdefault(f"h{h}_{m}", 0)
    save("coincidences.json", counts)
    print(len(rows), len(counts))


if __name__ == "__main__":
    compare(*sys.argv[1:])
