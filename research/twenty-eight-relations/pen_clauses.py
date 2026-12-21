"""Re-check fixed grammatical slots without filtering away other epithets. Literal forms only."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
import re
from itertools import product
from names import panel, inputs, write, dump
from sources import inv
from amounts import VALUES
from pen_transfer import BASE, ORDER, LEAD, mark

ARTICLE = re.compile(r"^ال[ء-يپچژگک]+$")
NUMBER = re.compile(r"(?<!\d)(?:152|251)(?!\d)")
TRA = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def figures(s):
    for m in NUMBER.finditer(s.translate(TRA)):
        yield m


def sign(tags):
    if len(tags) != 3 or not all(g in VALUES for g in tags):
        return "-"
    v = [VALUES[g] for g in tags]
    if len({str(u)[0] for u in v}) != 1:
        return "-"
    return "".join(str(len(str(u))) for u in v)


def frames(w):
    for k, t in enumerate(w):
        if t not in ("هو", "لهو") or not k or not ARTICLE.fullmatch(w[k - 1]):
            continue
        for a, b in product(range(3), repeat=2):
            j = k + 1 + a
            if j + 1 >= len(w) or not all(map(ARTICLE.fullmatch, w[k + 1 : j + 1])):
                continue
            if w[j + 1] == "وهو":
                h = j + 1
            elif w[j + 1 : j + 3] == ["و", "هو"]:
                h = j + 2
            else:
                continue
            z = h + 1 + b
            if z >= len(w) or not all(map(ARTICLE.fullmatch, w[h + 1 : z + 1])):
                continue
            yield k - 1, j, z, a, b, h


def main(*args):
    rows = defaultdict(list)
    cnt = defaultdict(Counter)
    heading = set()
    for key, _, raw in inv.records(Path(args[0])):
        for p, s in enumerate(inv.paragraphs(raw), 1):
            for m in figures(s):
                heading.add(key)
                rows["heading"].append(
                    (
                        key,
                        p,
                        m.start() + 1,
                        m.group(),
                        s[max(0, m.start() - 23) : m.end() + 25].replace("\n", " "),
                    )
                )
    for x in inputs(args):
        w = x.w
        k = x.key
        a = panel(x)
        c = cnt[a]
        for i, j, z, u, v, h in frames(w):
            if x.at[z][0] != x.at[i][0]:
                continue
            forms = (w[i], w[j], w[z])
            pattern = "".join(t[2] for t in forms)
            order = sign(pattern)
            approx = "".join(w[p][2] for p in (i, i + 2, h + 1))
            typ = "exact" if u == v == 1 else "wide"
            supported = all(t in BASE for t in forms)
            led = all(LEAD.get(t[2]) == t for t in forms)
            r = mark(x, i)
            if (
                typ == "exact"
                or k in heading
                or order != "-"
                or a in ("BB", "BH", "BRL")
                or sign(approx) != "-"
            ):
                rows["grammar"].append(
                    (
                        a,
                        k,
                        typ,
                        u,
                        v,
                        x.refs([i, j, z]),
                        pattern,
                        order,
                        ORDER.get(pattern, "-"),
                        approx,
                        sign(approx),
                        int(supported),
                        int(led),
                        r,
                        int(k in heading),
                        " ".join(w[i : z + 1]),
                    )
                )
            for mode in ("any", typ):
                if (
                    mode == "any"
                    and z + 1 < len(w)
                    and x.at[z + 1][0] == x.at[i][0]
                    and ARTICLE.fullmatch(w[z + 1])
                ):
                    continue
                c[mode] += 1
                if order != "-":
                    c[mode + "_" + order] += 1
                if supported:
                    c[mode + "_lexicon"] += 1
                if led:
                    c[mode + "_headwords"] += 1
                if sign(approx) != "-":
                    c[mode + "_first_" + sign(approx)] += 1
        if a not in ("BB", "BH", "BRL"):
            continue
        for j, t in enumerate(w):
            if t not in ("المشفق", "الناطق", "ربنا", "الرحمن"):
                continue
            if (
                (t in ("الناطق", "المشفق") and j + 1 < len(w) and w[j + 1] in ("الكريم", "البصير"))
                or (w[j : j + 2] == ["ربنا", "الرحمن"])
                or (t == "الرحمن" and w[j + 1 : j + 3] == ["لهو", "المشفق"])
            ):
                rows["snippets"].append(
                    (a, k, x.loc(j), " ".join(w[j : j + 2]), " ".join(w[max(j - 3, 0) : j + 6]))
                )
        # Every 3-article window within five in the same paragraph, irrespective of other vocabulary.
        article = []
        for j, t in enumerate(w):
            u = t[1:] if t.startswith(("وال", "فال")) else t
            if not ARTICLE.fullmatch(u):
                continue
            article.append((j, u))
            if len(article) < 3:
                continue
            (i, p), (m, q), (n, r) = article[-3:]
            if x.at[i][0] != x.at[n][0] or max(n - m, m - i) > 5:
                continue
            letters = p[2] + q[2] + r[2]
            c["article_triples"] += 1
            if letters in ORDER or sign(letters) in ("123", "321"):
                led = all(LEAD.get(v[2]) == v for v in (p, q, r))
                rows["article"].append(
                    (a, k, x.refs([i, m, n]), letters, sign(letters), int(led), p, q, r)
                )
                c["article_" + sign(letters)] += 1
                if led:
                    c["article_representative"] += 1
    for tag, file, headers in [
        ("heading", "pen-signatures.csv", "work paragraph position value snippet"),
        (
            "grammar",
            "pen-clauses.csv.gz",
            "panel work pattern before_Y before_Z endpoints initials order four_rows alternatives other_order vocabulary leaders cue has_digit phrase",
        ),
        ("snippets", "pen-collocations.csv.gz", "panel work position pair snippet"),
        (
            "article",
            "pen-articles.csv.gz",
            "panel work positions initials order leaders first second third",
        ),
    ]:
        write(file, headers, rows[tag])
    dump("pen-clauses.json", cnt)


if __name__ == "__main__":
    main(*sys.argv[1:])
