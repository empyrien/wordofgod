"""When does one element become the next? Exhaustive lexical checks."""

from collections import Counter, defaultdict
from itertools import permutations
import sys

from directions import ALIASES, distance, motion, cue
from amounts import FORMS
from sources import save, table, works


# Do not count bare ما (= what) as water. Preserve joined Persian forms
# such as آبش and خاکش. ارضها etc are unavoidably ambiguous.
def noun_forms(groups):
    out = {}
    for k, names in enumerate(groups, 1):
        for stem in names.split():
            for join in ("", "و", "ف"):
                for prefix in ("", "ل", "ب", "ك"):
                    for suffix in (
                        "",
                        "ه",
                        "ي",
                        "ك",
                        "نا",
                        "ها",
                        "هم",
                        "هن",
                        "هما",
                        "كم",
                        "كن",
                        "ش",
                        "م",
                        "ت",
                        "شان",
                        "هايش",
                        "ا",
                        "تان",
                        "مان",
                    ):
                        pref = join + prefix
                        out[pref + stem + suffix] = str(k)
                        if not suffix or suffix in ("ا", "ي"):
                            out[pref + ("ل" if prefix == "ل" else "ال") + stem + suffix] = str(k)
    return out


ELEMENTS = ALIASES["elements"] | noun_forms(
    ("نار نيران اتش", "هواء هوائ هوا باد", "ماء مائ مياه اب", "تراب ارض خاك")
)
QUAL = noun_forms(
    (
        "حرارة حراره حرارت حار حارة حاره حر گرم گرمي",
        "رطوبة رطوبه رطوبت رطب رطبه رطبة تر تري",
        "برودة بروده برودت برد بارد بارده باردة سرد سردي",
        "يبوسة يبوسه يبوست يابس يابسة يابسه خشك خشكي",
    )
)
CORE = noun_forms(("حرارة حراره حرارت", "رطوبة رطوبه رطوبت", "برودة بروده برودت", "يبوسة يبوسه يبوست"))
MIN = {"من", "ومن", "فمن"}
ORDERS = ["".join(x) for x in permutations("1234")]


def hits(w):
    return [
        (i, ELEMENTS[t] if t in ELEMENTS else "3")
        for i, t in enumerate(w)
        if t in ELEMENTS or (t in ("ما", "وما") and w[i + 1 : i + 2] == ["ء"])
    ]


def series(items, size=4):
    """Keep shortest full span with all intervening repeated mentions.
    Test gaps on every link, not by discarding repeated intermediate nouns.
    End a run on the first occurrence of the last member.
    """
    for start in range(len(items) - size + 1):
        labs, path = [], []
        for i, k in items[start:]:
            if path and i - path[0] >= 80:
                break
            if labs and k == labs[-1]:
                if len(labs) == 1:
                    break  # Start with the last mention of the first label.
            elif k in labs:
                break
            else:
                labs.append(k)
            path.append(i)
            if len(labs) == size:
                yield "".join(labs), path
                break


def links(items, size=4):
    n = 2 * (size - 1)
    for j in range(len(items) - n + 1):
        frag = items[j : j + n]
        at, labs = zip(*frag)
        if at[-1] - at[0] >= 35 or distance(at) > 6:
            continue
        if labs[1::2][:-1] == labs[2::2] and len(set(labs)) == size:
            yield "".join(labs[0::2] + labs[-1:]), list(at)


def following(w, i):
    names = [FORMS[t][0] for t in w[i + 1 : i + 16] if t in FORMS]
    # Short letter names are retained as an obstacle for strict adjacency.
    after = "".join(names)
    return after, int("كن" in after), int("ك" in after and "ن" in after[after.index("ك") + 1 :])


def quadrants(x, items, vocab, name):
    # Two qualities before the next element in at most ten tokens after
    # each of four consecutive elements. Require exactly two different
    # quality mentions. Record all, without imposing a canonical pairing.
    w = x.w
    seq = []
    for z, (i, e) in enumerate(items):
        j = min(len(w), i + 11, items[z + 1][0] if z + 1 < len(items) else len(w))
        q = [n for n in range(i + 1, j) if w[n] in vocab]
        labels = "".join(vocab[w[n]] for n in q)
        if len(q) != 2 or len(set(labels)) != 2:
            seq = []
            continue
        seq.append((i, e, labels, q))
        if len(seq) < 4:
            continue
        s = seq[-4:]
        mapping = {a: b for _, a, b, _ in s}
        if len(mapping) < 4 or q[-1] - s[0][0] >= 80:
            continue
        qs = [mapping[c] for c in "1234"]
        ps = [j for i, e, b, q0 in s for j in [i, *q0]]
        pairs = ["14", "21", "32", "43"]
        good = sum(set(a) == set(b) for a, b in zip(qs, pairs))
        exact = sum(a == b for a, b in zip(qs, pairs))
        yield [
            x.key,
            name,
            "".join(a for _, a, _, _ in s),
            " ".join(qs),
            good,
            exact,
            x.refs(ps),
            " ".join(w[j] for j in ps),
        ]


def main(collection, extra):
    rows, qrows, ends, weaker = [], [], [], []
    counts, cases = defaultdict(Counter), defaultdict(set)
    for x in works(collection, extra):
        w = x.w
        items = hits(w)
        if len({k for _, k in items}) < 3:
            continue
        for label, vocab in (("nouns", CORE), ("expanded", QUAL)):
            qrows.extend(quadrants(x, items, vocab, label))
        markers = None
        for mode, gen in (
            ("run", series(items)),
            ("chain", links(items)),
            ("short", links(items, 3)),
            ("triple", series(items, 3)),
        ):
            for order, ps in gen:
                a, b = ps[0], ps[-1]
                d, gap = b - a + 1, distance(ps)
                prefix = "".join(str(int(p > 0 and w[p - 1] in MIN)) for p in ps[::2])
                names, kn, either = following(w, b)
                # All orders. The span is inclusive. 4 and 6 mean *intervening*.
                base = [
                    x.key,
                    mode,
                    order,
                    x.refs(ps),
                    d,
                    gap,
                    " ".join(w[p] for p in ps),
                    prefix,
                    names,
                    kn,
                    either,
                ]
                for condition, accepted in (
                    ("80", True),
                    ("80g4", gap <= 4),
                    ("35g6", d <= 35 and gap <= 6),
                    (
                        "35g6_min",
                        d <= 35 and gap <= 6 and "0" not in prefix and mode in ("chain", "short"),
                    ),
                    ("35g6_kn", d <= 35 and gap <= 6 and kn),
                    ("35g6_any_kn", d <= 35 and gap <= 6 and either),
                ):
                    if accepted:
                        key = "/".join((x.author, mode, condition))
                        counts[key][order] += 1
                        cases[key, order].add(x.key)
                if mode in ("run", "chain"):
                    if markers is None:
                        markers = {i: k for i, t in enumerate(w) if (k := cue(t))}
                    rows.append(base + motion(x, a, b, markers))
                elif mode == "short" or (d <= 35 and gap <= 6 and set(order) == set("123")) or either:
                    weaker.append(base)
        for i, k in items:
            if k == "1" and following(w, i)[2]:
                ends.append([x.key, x.loc(i), w[i], *following(w, i)])
    header = "id type order positions width max_gap forms prepositions following consecutive_kn any_kn"
    table("elements.csv", header + " nearest before internal after", rows)
    table("triples.csv", header, weaker)
    table("endings.csv", "id position fire following consecutive_kn any_kn", ends)
    table(
        "qualities.csv",
        "id type element_order pairs_by_element unordered direct positions words",
        qrows,
    )
    result = {
        k: {order: [c[order], len(cases[k, order])] for order in ORDERS}
        for k, c in counts.items()
        if k.split("/")[1] in ("run", "chain")
    }
    for key in ("BB", "BH", "AB", "IT"):
        for kind in ("run", "chain"):
            for name in ("80", "80g4", "35g6", "35g6_min", "35g6_kn", "35g6_any_kn"):
                if kind == "run" and name.endswith("_min"):
                    continue
                result.setdefault("/".join((key, kind, name)), {a: [0, 0] for a in ORDERS})
    save(
        "elements.json",
        dict(
            four=result,
            three={k: v for k, v in counts.items() if k.split("/")[1] in ("short", "triple")},
        ),
    )
    print(len(rows), len(weaker), len(qrows), len(ends))


if __name__ == "__main__":
    main(*sys.argv[1:])
