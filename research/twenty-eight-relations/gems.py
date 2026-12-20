"""Frozen noun families. Lexical hits to audit, including ambiguous la'l and first/other."""

from bisect import bisect_left, bisect_right
from collections import defaultdict, Counter
from itertools import chain, groupby
from pathlib import Path
import sys

from names import write, dump
from sources import works
from school import samples
from tables import value
from colours import index, COL, ADDED, DEV, sensitive
from mirrors import MORE
from connector import FAMILY
from acts import VERB, FORM

WORDS = "ابهي اعلي اقوي ابقي".split()
NAMES = index(WORDS)
PLAIN = {
    pre + a + word: str(j)
    for j, word in enumerate(WORDS, 1)
    for pre in ("", "و", "ف")
    for a in ("", "ال")
}
GEM = index(
    (
        "الماس الماسه الماسة الماسا",
        "لعل لعلا",
        "زمرد زمردا زمردة زمرده",
        "ياقوت ياقوتا ياقوتة ياقوته يواقيت",
    )
)
DRINK = index(("ماء مياه اب", "لبن لبنا شير", "خمر خمرا خمرة خمره باده", "عسل عسلا انگبين"))
ROLE = MORE | index(
    (
        "اول اولون اولين اولي اوايل اوائل",
        "اخر اخرون اخرين اخري اواخر",
        "ظاهر ظاهرة ظاهره ظاهرون ظاهرين",
        "باطن باطنة باطنه باطنون باطنين",
    )
)
C = (
    COL
    | ADDED
    | index(("بيض بياض مبيضة مبيضه بيضا", "صفر مصفرة مصفره", "خضر مخضرة مخضره", "حمر محمرة محمره"))
)
R = index(("بهاء بها", "علو", "قوة قوه", "بقاء بقا"))
D = DEV | index(
    ("مسبحون مسبحين تسبيحه", "حمد حمده حمدك حامدون حامدين", "موحدين موحدون", "مكبرين مكبرون")
)
A = VERB | FORM | index(("خلق الخلق", "رزق", "موت ممات", "حياة حيوة حيات حيوه"))


def positions(w, idx):
    return [(i, idx[t]) for i, t in enumerate(w) if t in idx]


class Hits:
    def __init__(self, z):
        self.z = z
        self.i = [i for i, r in z]

    def between(self, a, b):
        return self.z[bisect_left(self.i, a) : bisect_right(self.i, b)]

    def within(self, i, n):
        return self.between(i - n, i + n)

    def letters(self, a, b):
        return "".join(r for j, r in self.between(a, b))


def raw_gems(w):
    # Retain la'l only in a defined context, flag uncoloured examples near another gem.
    tokens = positions(w, GEM)
    near = Hits([(i, r) for i, r in tokens if r != "2"])
    for i, r in tokens:
        if r != "2" or any(C.get(t) == "2" for t in w[max(0, i - 1) : i + 2]) or near.within(i, 40):
            yield i, r


def liquid(w):
    # Do not make a two-river sequence out of water of wine.
    for i, r in positions(w, DRINK):
        if r == "1" and i + 1 < len(w) and DRINK.get(w[i + 1]) == "3":
            continue
        yield i, r


def labelled(x, found):
    return " ".join(x.w[i] for i, r in found)


def refs(x, z):
    return x.refs([i for i, r in z])


def bind(x):
    w = x.w
    return dict(
        name=Hits(positions(w, NAMES)),
        plain=Hits(positions(w, PLAIN)),
        role=Hits(positions(w, ROLE)),
        liquid=Hits(list(liquid(w))),
        gem=Hits(list(raw_gems(w))),
        colour=Hits(positions(w, C)),
        noun=Hits(positions(w, R)),
        devotion=Hits(positions(w, D)),
        act=Hits(positions(w, A)),
    )


def blocks(z):
    return [(g, list(v)) for g, v in groupby(z, key=lambda m: m[1])]


def fours(z, repeat=False):
    a = blocks(z) if repeat else [(r, [(i, r)]) for i, r in z]
    for j in range(len(a) - 3):
        q = a[j : j + 4]
        v = "".join(t[0] for t in q)
        if len(set(v)) == 4:
            yield v, [q[0][1][-1]] + [t[1][0] for t in q[1:]]


def cover(x, tag, fields, out, stats):
    v = fields[tag]
    k = x.key[:2]
    for repeat in (False, True):
        mode = "run" if repeat else "single"
        s = stats[k + "-" + tag + "-" + mode]
        s["words"] += len(v.z)
        s["records"] += int(bool(v.z))
        s["records_with_all"] += int(len({t[1] for t in v.z}) == 4)
        for order, f in fours(v.z, repeat):
            a, b = f[0][0], f[-1][0]
            span = b - a + 1
            s["all"] += 1
            if span <= 150:
                s["local"] += 1
                s[order] += 1
            if span > 150 and tag not in ("name", "plain", "gem"):
                continue
            work = x.key
            sides = [hits.letters(a - 40, b + 40) if span <= 150 else "" for hits in fields.values()]
            out["suites"].append(
                (
                    work,
                    tag,
                    mode,
                    x.loc(a),
                    x.loc(b),
                    span,
                    order,
                    refs(x, f),
                    labelled(x, f),
                    sensitive(x.w[max(0, a - 40) : b + 41]) if span <= 150 else "",
                    *sides,
                )
            )
            if (
                span <= 150
                and tag in ("gem", "name", "role", "liquid")
                and work[:2] in ("BH", "BB")
                and not repeat
            ):
                for other, z in fields.items():
                    if other in (tag, "plain"):
                        continue
                    for side in (1, -1):
                        link = []
                        q = v.i.index(a)
                        for step, (p, r) in enumerate(f):
                            neighbor = q + step + side
                            stop = v.i[neighbor] if 0 <= neighbor < len(v.i) else p + side * 41
                            cand = [
                                (j, t)
                                for j, t in z.within(p, 40)
                                if 0 < side * (j - p) < side * (stop - p)
                            ]
                            loc = cand[0 if side == 1 else -1] if cand else None
                            link.append(loc)
                        bits = "".join(t[1] if t else "-" for t in link)
                        if bits == "----":
                            continue
                        out["relations"].append(
                            (
                                work,
                                tag,
                                x.loc(a),
                                order,
                                other,
                                side,
                                bits,
                                " ".join(x.loc(t[0]) if t else "-" for t in link),
                                " ".join(x.w[t[0]] if t else "-" for t in link),
                            )
                        )


def collates(x, fields, out):
    # Keep all four gem types. A reported distance of one is direct contact.
    w = x.w
    g = fields["gem"]
    for i, r in g.z:
        colored = r != "2" or any(C.get(t) == "2" for t in w[max(0, i - 1) : i + 2])
        out["gem"].append(
            (
                x.key,
                x.loc(i),
                FAMILY.get(x.key, x.key),
                r,
                w[i],
                int(colored),
                " ".join(w[max(0, i - 2) : i + 3]),
            )
        )
        for tag, target in fields.items():
            if tag in ("plain", "gem"):
                continue
            z = target.within(i, 40)
            if not z:
                continue
            near = min(abs(k - i) for k, t in z)
            for j, t in z:
                a, b = sorted((i, j))
                root = fields["noun"].letters(a + 1, b - 1)
                other = fields["gem"].letters(a + 1, b - 1)
                c = fields["colour"].letters(a + 1, b - 1)
                out["collates"].append(
                    (
                        x.key,
                        x.loc(i),
                        r,
                        w[i],
                        int(colored),
                        tag,
                        x.loc(j),
                        t,
                        w[j],
                        j - i,
                        int(abs(j - i) == near),
                        int(sum(abs(k - i) == near for k, q in z) > 1),
                        other,
                        root,
                        c,
                    )
                )
    for j, (i, r) in enumerate(fields["liquid"].z):
        end = fields["liquid"].i[j + 1] if j + 1 < len(fields["liquid"].i) else len(w)
        match = fields["noun"].between(i + 1, i + 1)
        g12 = g.between(i + 1, min(end - 1, i + 12))
        g40 = g.between(i - 40, i + 40)
        out["drink"].append(
            (
                x.key,
                x.loc(i),
                FAMILY.get(x.key, x.key),
                r,
                w[i],
                w[i + 1] if i + 1 < len(w) else "",
                match[0][1] if match else "",
                "".join(a for p, a in g12),
                refs(x, g12),
                labelled(x, g12),
                "".join(a for p, a in g40),
                refs(x, g40),
                labelled(x, g40),
            )
        )
    for i, r in fields["name"].z:
        for j, t in fields["role"].within(i, 1):
            if i != j:
                out["direct"].append((x.key, x.loc(i), r, w[i], x.loc(j), t, w[j], j - i))


def openings(x, out):
    w = x.w
    for i in range(len(w) - 3):
        if w[i] not in {"بسم", "وبسم", "فبسم"} or w[i + 1] != "الله":
            continue
        a = w[i + 2]
        b = w[i + 3]
        first = x.at[i][1] == 1
        pos = "initial" if i == 0 else ("paragraph" if first else "other")
        scope = "one" if x.at[i][0] == x.at[i + 3][0] else "cross"
        rawlen = " ".join(str(len(t)) for t in w[i : i + 4])
        nums = "3 4 " + str(len(a)) + " " + str(len(b))
        out["intro"].append(
            (
                x.key,
                x.loc(i),
                pos,
                scope,
                " ".join(w[i : i + 4]),
                rawlen,
                nums,
                a,
                b,
                int(a.startswith("ال") and b.startswith("ال")),
                sensitive(w[max(0, i - 40) : i + 44]),
                " ".join(t for t in w[max(0, i - 40) : i + 44] if t in ROLE),
            )
        )


def reversed_intro(lst):
    d = defaultdict(set)
    for v in lst:
        if v[3] == "one" and v[7] != v[8] and v[9]:
            d[(v[7], v[8])].add((v[0], v[1]))
    return [v for v in lst if v[3] == "one" and (v[8], v[7]) in d]


def main(corpus, extra, school):
    out = defaultdict(list)
    stats = defaultdict(Counter)
    tags = ("name", "plain", "gem", "liquid", "role")
    for x in chain(works(corpus, Path(extra)), samples(Path(school))):
        if x.key[:2] not in ("BB", "BH", "AB", "SA", "SK"):
            continue
        fields = bind(x)
        if x.key[:2] in ("BB", "BH"):
            openings(x, out)
        for tag in tags:
            cover(x, tag, fields, out, stats)
        collates(x, fields, out)
    basics = "id family mode start end span order at words direction name plain role liquid gem colour noun devotion act"
    write("suites.csv.gz", basics, out["suites"])
    write(
        "inscriptions.csv",
        basics,
        [
            r
            for r in out["suites"]
            if r[0][:2] in ("BB", "BH") and r[1] in ("name", "plain", "gem") and r[2] == "single"
        ],
    )
    write(
        "pairings.csv.gz",
        "id family start order target side sequence positions words",
        out["relations"],
    )
    write("gemstones.csv", "id position cluster type token unambiguous_or_coloured phrase", out["gem"])
    write(
        "near-gem.csv.gz",
        "id gem_at gem stone coloured group at rank word distance closest tie gems_between nouns_between colours_between",
        out["collates"],
    )
    write(
        "drink-links.csv.gz",
        "id start cluster drink word next root gems12 at12 words12 gems40 at40 words40",
        out["drink"],
    )
    write("direct-names.csv", "id at name form predicate_at predicate word side", out["direct"])
    head = "id at position scope words lengths without_conjunction third fourth both_articles direction roles"
    write("invocations.csv", head, out["intro"])
    write("both-ways.csv", head, reversed_intro(out["intro"]))
    write(
        "four-names.csv",
        "index form bare final_as_alif with_allah final_as_alif_with_allah",
        [
            (i, s, value(s), value(s[:-1] + "ا"), 66 + value(s), 66 + value(s[:-1] + "ا"))
            for i, s in enumerate(WORDS, 1)
        ],
    )
    dump("gems.json", dict(stats))


if __name__ == "__main__":
    main(*sys.argv[1:])
