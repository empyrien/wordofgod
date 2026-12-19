"""Measure completions at every beginning. Marginals include non-matches."""

from collections import Counter, defaultdict
from hashlib import sha256
import csv
import re
import sys

from sources import HERE, save, table
from voice import FORMS, all_works, utterances, follow, head

# The existing components use seven-word overlap and have been published
# separately. Keep records without a cluster separate. No cross-author merge.
FAMILY = {
    r["pin"]: r["main"]
    for r in csv.DictReader((HERE.parent / "text-families" / "components.csv").open(encoding="utf8"))
}
VERSE = re.compile(
    r"(?P<a>يحيي?|تحيي?|نحيي?|يميت|تميت|نميت)و(?P<b>يحيي?|تحيي?|نحيي?|يميت|تميت|نميت)(?P<c>ثم|و)(?P<d>يحيي?|تحيي?|نحيي?|يميت|تميت|نميت)(?P<e>ثم|و)(?P<f>يحيي?|تحيي?|نحيي?|يميت|تميت|نميت)"
)


def short_hash(words):
    return sha256(" ".join(words).encode()).hexdigest()[:20]


def joined_search(x):
    """Independently ignore all spaces, then require the same person,
    actual four words, and union with the precise boundaries. Every
    newly found string must be inspected, including overlaps."""
    w = x.w
    loc = 0
    offset = 0
    for m in VERSE.finditer("".join(w)):
        while offset + len(w[loc]) <= m.start():
            offset += len(w[loc])
            loc += 1
        raw = [m[s] for s in "abdf"]
        marks = [FORMS[t] for t in raw]
        seq = "".join(s[1] for s in marks)
        if len({s[0] for s in marks}) != 1 or seq not in ("LDDL", "DLLD"):
            continue
        j = loc
        q = offset + len(w[loc])
        while q < m.end():
            j += 1
            q += len(w[j])
        yield [
            x.key,
            x.loc(loc),
            x.loc(j),
            marks[0][0],
            seq,
            m["c"],
            m["e"],
            sum(s[2] for s in marks),
            " ".join(w[loc : j + 1]),
        ]


def verb_rows(x):
    w = x.w
    internal = set()
    for ps, seq, g, kind, short in utterances(w):
        a, b = ps[:2]
        if seq in ("LDDL", "DLLD"):
            internal.add(ps[2])
        matches = False
        middle = follow(w, b)
        form = head(w[a])
        second = follow(w, a)[2]
        h = FORMS[form][2] + FORMS[second][2]
        c, d, actual, letter = "-", "-", "--", ""
        if middle:
            j, c, word = middle
            last = follow(w, j)
            if last:
                q, d, tail = last
                matches = word == second and tail == form and d == "و"
                actual = "".join(
                    "A" if t == form else "B" if t == second else "X" for t in (word, tail)
                )
                letter = word if c == "ثم" else ""
        elif w[b + 1 : b + 2] == ["ثم"]:
            c = "ثم"
        # Canonicalize detached waw in *contexts* too. Twelve lexical
        # words, excluding detached و. Keep paragraphs explicitly.
        left = [s for s in w[max(0, a - 26) : a] if s != "و"][-12:]
        right = [s for s in w[ps[-1] + 1 : ps[-1] + 27] if s != "و"][:12]
        yield [
            x.key,
            FAMILY.get(x.key, x.key),
            x.loc(a),
            kind,
            seq[:2],
            h,
            g[0],
            c,
            d,
            actual,
            int(matches),
            int(a in internal),
            short_hash(left),
            short_hash(right),
            int(x.at[a][0] == x.at[ps[-1]][0]),
            letter,
        ]


def grammar(x):
    w = x.w
    for i, t in enumerate(w):
        if len(t) < 3 or i + 2 >= len(w):
            continue
        first = follow(w, i, False)
        if not first or len(first[2]) < 3:
            continue
        j, _, b = first
        second = follow(w, j)
        if not second:
            if w[j + 1 : j + 2] not in (["ثم"], ["و"]):
                continue
            c = w[j + 1]
            u, v = "", ""
        else:
            m, c, u = second
            third = follow(w, m, False)
            v = third[2] if third else ""
        for name, a in (("literal", t), ("normalized", head(t))):
            if len(a) < 3:
                continue
            kind = "life" if a in FORMS and b in FORMS else "other"
            if a == b:
                pattern = "AABB" if u == v and u != a and len(u) >= 3 else "AAxx"
            elif u == b and v == a:
                pattern = "ABBA"
            elif u == a and v == b:
                pattern = "ABAB"
            else:
                pattern = "ABxx"
            yield [x.key, name, kind, x.loc(i), a, b, c, pattern]


def main(collection, extra, simple, early):
    counts = defaultdict(Counter)
    eligible = defaultdict(lambda: defaultdict(set))
    occ = defaultdict(Counter)
    turns, after, raw, joined = [], [], [], []
    for x in all_works(collection, extra, simple, early):
        a = x.author
        after.extend(verb_rows(x))
        joined.extend(joined_search(x))
        for sample in grammar(x):
            k, mode, kind, pos, f, g, c, patt = sample
            counts["/".join((a, mode, kind, c))][patt] += 1
            if patt in ("ABBA", "ABAB", "AABB"):
                turns.append(sample)
            if mode == "normalized" and c == "ثم" and kind == "other" and f != g:
                occ[f, g][a] += 1
                if patt == "ABBA":
                    eligible[f, g][a].add(k)
                if a in ("BB", "BH"):
                    raw.append(sample)
    keys = {key for key, s in eligible.items() if len(s.get("BB", ())) >= 2}
    turns_bb = Counter((f, g) for k, m, t, p, f, g, c, o in raw if k.startswith("BB") and o == "ABBA")
    qualified = {z for z in keys if turns_bb[z] * 2 >= occ[z]["BB"]}
    table(
        "turn-verbs.csv",
        "id family position person start short first middle last roles correct internal before12 after12 paragraph next",
        after,
    )
    table("turn-spaces.csv", "id start end person order middle last short forms", joined)
    table("refrains.csv", "id mode type position a b middle pattern", turns)
    table(
        "transfer.csv",
        "id mode type position a b middle pattern",
        [s for s in raw if (s[4], s[5]) in qualified],
    )
    save(
        "connector.json",
        dict(
            counts=counts,
            bb_two_records={
                " ".join(k): [turns_bb[k], occ[k]["BB"], int(k in qualified)] for k in keys
            },
        ),
    )
    print(len(after), len(joined), len(turns), len(keys), len(qualified))


if __name__ == "__main__":
    main(*sys.argv[1:])
