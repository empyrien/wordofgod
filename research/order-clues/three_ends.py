"""Three written participle forms. A census of reversal and doubled spacing."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
from bisect import bisect_right
from hashlib import sha256
from xml.etree import ElementTree as ET
import sys
from mirror_verbs import passive, close
from read_streams import family
from intact_spans import library, save
from stage import read, normalize
from circle_text import conjunctions
from read_screen import load
from number_lookup import write


HERE = Path(__file__).resolve().parent
BOOK = "BB00005"
LETTER = "BB00426"
NAMES = ("معروف", "موصوف", "محبوب")
ROOTS = tuple(passive(w)[0] for w in NAMES)
assert ROOTS == ("عرف", "وصف", "حبب")
LABELS = ("BB", "BH", "AB", "IT")
ORDERS = tuple("".join(p) for p in permutations("123"))
# Preserve prefix information. Core spelling starts with the mim.
FLAGS = {"م": "b", "الم": "a", "وم": "w", "والم": "d"}


def official(path):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == load(HERE / "temple-sources.json")[-1]["sha256"]
    (p,) = [
        z
        for z in ET.fromstring(raw).iter()
        if any(x.get("id") == "808165786" and x.tag.endswith("a") for x in z)
    ]
    return normalize("".join(p.itertext()))


def versions(w, ps, ns, other):
    j = ns.index(9)
    a, b = ps[j : j + 2]
    old = w[a:b]
    assert len(old) == 62 and old[19] == "اموصوف"
    yield "inventory", w, ps
    yield "single_edit", w[: a + 19] + ("الموصوف",) + w[a + 20 :], ps
    new = tuple(conjunctions(other).split())
    assert len(new) == 61
    yield "published", w[:a] + new + w[b:], ps[: j + 1] + [n - 1 for n in ps[j + 1 :]]


def article_word(root, flag):
    x, y, z = root
    p = {v: k for k, v in FLAGS.items()}[flag]
    return p + x + y + "و" + z


def positions(starts, nums, ids):
    ix = [bisect_right(starts, t) - 1 for t in ids]
    return [[nums[j], t - starts[j] + 1] for t, j in zip(ids, ix)]


def tag(three):
    return "".join(str(ROOTS.index(v) + 1) for v in three)


def shapes(w):
    marks = {}
    for i, token in enumerate(w):
        root, p = passive(token)
        if root:
            f = FLAGS[p]
            assert article_word(root, f) == token
            marks[i] = (root, f)
    return marks


def lattice(marks):
    if len(marks) < 3:
        return
    for i, (a, x) in marks.items():
        for delta in range(1, 21):
            b = marks.get(i + delta)
            if not b or a == b[0]:
                continue
            c = marks.get(i + 2 * delta)
            if c and c[0] != b[0] and c[0] != a:
                yield i, delta, (a, b[0], c[0]), x + b[1] + c[1]


def particular(w, starts, nums, m, prefix):
    valid = "bawd" if prefix else "ba"
    t = {i: r for i, (r, f) in m.items() if r in ROOTS and f in valid}
    indices = list(t)
    tri = []
    best = set()

    def note(ii, adjacent):
        if ii in best:
            return
        r = tuple(t[j] for j in ii)
        if len(set(r)) != 3:
            return
        i, j, k = ii
        tri.append(
            dict(
                order=tag(r),
                at=[x + 1 for x in ii],
                local=positions(starts, nums, ii),
                gaps=[j - i, k - j],
                flags="".join(m[q][1] for q in ii),
                consecutive=adjacent,
                short=max(j - i, k - j) <= 20,
            )
        )
        best.add(ii)

    for i in range(len(indices) - 2):
        note(tuple(indices[i : i + 3]), True)
    for j in indices:
        for i in range(max(0, j - 20), j):
            if i not in t or t[i] == t[j]:
                continue
            for k in range(j + 1, j + 21):
                if k in t:
                    note((i, j, k), False)
    # Anchor on two exact terms. Treat a prefixed conjunction as an edit
    # in the narrower pass and as an accepted form in the wider one.
    near = []
    starts_checked = set()
    for i, j in combinations(indices, 2):
        if j - i > 40 or t[i] == t[j]:
            continue
        d = j - i
        options = [(i - d, i, j), (i, j, j + d)]
        if d % 2 == 0:
            options.append((i, i + d // 2, j))
        for ii in options:
            if ii in starts_checked or ii[0] < 0 or ii[2] >= len(w) or ii[1] - ii[0] > 20:
                continue
            starts_checked.add(ii)
            (v,) = [k for k in ii if k != i and k != j]
            (root,) = [r for r in ROOTS if r != t[i] and r != t[j]]
            if t.get(v) == root:
                continue
            good = [article_word(root, f) for f in valid if close(w[v], article_word(root, f))]
            if good:
                near.append(
                    dict(
                        at=[k + 1 for k in ii],
                        local=positions(starts, nums, ii),
                        order=tag(tuple(root if k == v else t[k] for k in ii)),
                        observed=w[v],
                        possible=good,
                        offset=ii.index(v) + 1,
                        d=ii[1] - ii[0],
                    )
                )
    return dict(n=len(t), found=tri, near=near)


def collect(cache, path, paths):
    published = official(path)
    blocks = {}
    tables = {}
    special = {}
    sizes = Counter()
    for k, w, starts, nums in library(paths):
        sizes[k[:2] + "_words"] += len(w)
        sizes[k[:2] + "_books"] += 1
        versions_in_book = (
            versions(w, starts, nums, published) if k == LETTER else [("other", w, starts)]
        )
        for version, words, ps in versions_in_book:
            m = shapes(words)
            if version in ("inventory", "other"):
                sizes[k[:2] + "_forms"] += len(m)
            h = tuple(lattice(m))
            part = {
                name: particular(words, ps, nums, m, mode)
                for name, mode in [("plain", False), ("waw", True)]
            }
            target = version if k == LETTER else k
            if h or part["waw"]["n"]:
                tables[target] = dict(
                    pin=k,
                    family=family(k),
                    special=part,
                    forms=[[i + 1, d, r, f] for i, d, r, f in h],
                    local=[positions(ps, nums, [i, i + d, i + 2 * d]) for i, d, _, _ in h],
                )
            if len(h):
                blocks[target] = (k, family(k), h, m)
            if k in (BOOK, LETTER):
                num = 619 if k == BOOK else 9
                idx = nums.index(num)
                special[target] = words[ps[idx] : ps[idx + 1]]
    inventory = {k: s for k, j, s in read(cache) if (k, j) in ((BOOK, 619), (LETTER, 9))}
    assert tuple(conjunctions(inventory[BOOK]).split()) == special[BOOK]
    texts = {
        "book": inventory[BOOK],
        "inventory": inventory[LETTER],
        "single_edit": inventory[LETTER].replace("اموصوف", "الموصوف"),
        "published": published,
    }
    places = {}
    for variant, text in texts.items():
        a = {}
        for key, s in (("joined", conjunctions(text)), ("as_spaced", text)):
            v = s.split()
            occ = [i + 1 for i, z in enumerate(v) if z in NAMES or z in ["ال" + x for x in NAMES]]
            a[key] = dict(
                n=len(v),
                at=occ,
                gaps=[b - a for a, b in zip(occ, occ[1:])],
                terms=[v[i - 1] for i in occ],
            )
        places[variant] = a
    return dict(sizes=sizes, positions=places), tables, blocks


def particular_counts(tables, version):
    out = {}
    for width in ("plain", "waw"):
        found = []
        near = []
        by = defaultdict(Counter)
        for u, data in tables.items():
            if data["pin"] == LETTER and u != version:
                continue
            k = data["pin"]
            source = k[:2]
            z = data["special"][width]
            by[source]["tokens"] += z["n"]
            for row in z["found"]:
                found.append(dict(pin=k, **row))
                by[source]["all"] += 1
                by[source]["adjacent"] += int(row["consecutive"])
                by[source]["short"] += int(row["short"])
                if row["short"]:
                    by[source][row["order"]] += 1
                    a, b = row["gaps"]
                    if a == b:
                        by[source]["even"] += 1
            near.extend(dict(pin=k, **v) for v in z["near"])
        out[width] = dict(summary=by, found=found, near=near)
    return out


def make_groups(blocks, version, wide, held):
    items = defaultdict(list)
    n = Counter()
    drop = {family(BOOK), family(LETTER)}
    pool = defaultdict(set)
    for v, (pin, fam, rows, m) in blocks.items():
        if pin == LETTER and v != version or held and fam in drop:
            continue
        for i, d, roots, flags in rows:
            if not wide and set(flags) - {"a", "b"}:
                continue
            n[pin[:2]] += 1
            pool[pin[:2]].add(fam)
            items[tuple(sorted(roots))].append((pin, fam, i + 1, d, roots, flags))
    return items, n, {k: len(v) for k, v in pool.items()}


def relation(x, y):
    return "".join(str(x.index(t) + 1) for t in y)


def paired(groups):
    for triple, occ in groups.items():
        for a, b in combinations(occ, 2):
            if a[1] == b[1]:
                continue
            # Shorter interval first. Tie break on record and initial word.
            u, v = sorted((a, b), key=lambda z: (z[3], z[0], z[2]))
            kind = relation(u[4], v[4])
            source = sorted((u[0][:2], v[0][:2]), key=LABELS.index)
            yield triple, "-".join(source), kind, u, v


def compare(blocks, version, wide, held):
    groups, totals, counts = make_groups(blocks, version, wide, held)
    detail = []
    stats = defaultdict(Counter)
    seen = defaultdict(set)
    votes = defaultdict(lambda: defaultdict(set))
    for key, label, order, x, y in paired(groups):
        a, b = x[3], y[3]
        constraints = ["any"]
        if b == a * 2:
            constraints.append("double")
            if (a, b) == (5, 10):
                constraints.append("five_ten")
        if a < b and x[5] == "bbb" and y[5] == "aaa":
            constraints += ["add_article_" + c for c in constraints]
        for k in constraints:
            for group in (label, "all"):
                name = group + ":" + k
                stats[name][order] += 1
                seen[name].add(key)
                votes[name][key].add(order)
        detail.append([label, order, x, y])
    table = {}
    for name, ctr in sorted(stats.items()):
        v = {s: sum(1 / len(g) for g in votes[name].values() if s in g) for s in ORDERS}
        table[name] = dict(
            n=sum(ctr.values()),
            distinct=len(seen[name]),
            pairs=[ctr[t] for t in ORDERS],
            vote=[round(v[o], 9) for o in ORDERS],
        )
    return dict(triples=totals, families=counts, sets=len(groups), table=table), detail


def test():
    assert tuple(article_word(r, "b") for r in ROOTS) == NAMES
    assert relation(ROOTS, ROOTS[::-1]) == "321"
    w = ("معروف", "ثم", "الموصوف", "ثم", "محبوب", "ومحبوب", "وموصوف", "ومعروف")
    m = shapes(w)
    assert len(list(lattice(m))) >= 2
    a = particular(w, [0, len(w)], [1], m, False)
    assert len(a["found"]) == 1 and a["found"][0]["order"] == "123"
    assert not particular(w, [0, len(w)], [1], m, True)["near"]


def main(paths, path, details):
    test()
    meta, tables, blocks = collect(paths[0], path, paths)
    meta.update(order=ORDERS, flags=FLAGS, special={}, comparisons={})
    pairs = {}
    for version in ("inventory", "single_edit", "published"):
        meta["special"][version] = particular_counts(tables, version)
        for wide in (False, True):
            for held in (False, True) if version == "inventory" else (False,):
                name = version + "_" + ("waw" if wide else "plain") + ("_held" if held else "")
                a, b = compare(blocks, version, wide, held)
                meta["comparisons"][name] = a
                pairs[name] = b
    save(dict(books=tables, pairs=pairs), details)
    return meta


if __name__ == "__main__":
    write(main(sys.argv[1:4], sys.argv[4], sys.argv[5]), sys.argv[6])
