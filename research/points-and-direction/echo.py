"""Does Q 57:3 appear near the same numerical and human examples?"""

from collections import Counter, defaultdict
import re
import sys

from sources import works, table, save, article

NAMES = ("الاول", "الاخر", "الظاهر", "الباطن")
STEMS = {"P": ("نقط", "نقاط"), "G": ("هندس",), "R": ("رقم", "رقوم"), "H": ("سمع",), "S": ("بصر",)}
WIDTHS = (125, 250, 500, 1000)
FAMILY = ("P", "GR", "HS", "PHS", "PGR", "GRHS", "PGRHS", "PGR@HS")
SEEK = re.compile("نقط|نقاط|هندس|رقم|رقوم|سمع|بصر")


def titles(w):
    """Adjacent four distinct titles, joined waw or separate waw/huwa."""
    for i, word in enumerate(w):
        if (
            not word.endswith("الاول")
            and not word.endswith("الاخر")
            and not word.endswith("الظاهر")
            and not word.endswith("الباطن")
        ):
            continue
        if article(word) not in NAMES:
            continue
        roles = []
        at = []
        for j in range(i, min(i + 12, len(w))):
            if w[j] in ("هو", "وهو", "و"):
                continue
            form = article(w[j])
            if form not in NAMES or form in roles:
                break
            roles.append(form)
            at.append(j)
            if len(roles) == 4:
                yield "".join(str(NAMES.index(f) + 1) for f in roles), at
                break


def events(w):
    out = []
    for i, word in enumerate(w):
        if SEEK.search(word):
            for label, patterns in STEMS.items():
                if any(p in word for p in patterns):
                    out.append((i, label))
        if word == "نفسك" and i and w[i - 1] in ("في", "وفي", "ففي"):
            out.append((i - 1, "@"))
    return out


def covers(events, pattern, core=None, width=1000):
    """Shortest inclusive spans. Only @HS orders those three events.
    Latest chain ending here dominates older chains for this right edge."""
    ordered = "@" in pattern
    required = set(pattern) - (set("@HS") if ordered else set())
    seq = {}
    at = {}
    if core:
        start, end = core
        events = [(i, k) for i, k in events if end - width < i < start + width]
    for i, k in events:
        if k not in pattern:
            continue
        if k in required:
            at[k] = i
        if ordered:
            if k == "@":
                seq[1] = (i,)
            elif k == "H" and 1 in seq:
                seq[2] = seq[1] + (i,)
            elif k == "S" and 2 in seq:
                seq[3] = seq[2] + (i,)
        if len(at) != len(required) or (ordered and 3 not in seq):
            continue
        span = {**at}
        if ordered:
            span.update(zip("@HS", seq[3]))
        places = list(span.values()) + (list(core) if core else [])
        a, b = min(places), max(places)
        if b - a < width:
            yield b - a + 1, a, b, span


def shortest(events, pattern, core=None):
    return min(covers(events, pattern, core), key=lambda x: x[:3], default=None)


def continuation(work):
    i = next(j for j, w in enumerate(work.w) if work.at[j][0] == 48 and w == "تنطق")
    body = work.w[i + 1 : i + 151]
    exact = re.compile("نطق|سمع|بصر")
    derived = re.compile("نطق|سمع|بصر|سميع|بصير|ناطق")
    devotion = re.compile("سبحان|تسبيح|تحميد|الحمد|تهليل|توحيد|تكبير|اكبر")

    def hits(p):
        return [[k, work.loc(i + k), v] for k, v in enumerate(body, 1) if p.search(v)]

    return dict(
        start=work.loc(i + 1),
        end=work.loc(i + 150),
        strict=hits(exact),
        expanded=hits(derived),
        devotional_screen=hits(devotion),
    )


def main(collection, extra):
    counts = defaultdict(Counter)
    qrows, broader = [], []
    groups = defaultdict(lambda: defaultdict(Counter))
    papers = defaultdict(set)
    titles_by_order = defaultdict(Counter)
    for x in works(collection, extra):
        author = x.author
        counts[author]["works"] += 1
        counts[author]["tokens"] += len(x.w)
        if x.key == "BH00020":
            save("continuation.json", continuation(x))
        e = events(x.w)
        q = list(titles(x.w))
        labels = set(k for _, k in e)
        for order, where in q:
            titles_by_order[author][order] += 1
            kind = author + ("/Q" if order == "1234" else "/other")
            papers[kind, "all", 0].add(x.key)
            vals = []
            for pattern in FAMILY:
                fit = shortest(e, pattern, (where[0], where[-1])) if set(pattern) <= labels else None
                vals.append(fit[0] if fit else "")
                if not fit:
                    continue
                length, a, b, places = fit
                for width in WIDTHS:
                    if length <= width:
                        groups[kind][pattern][width] += 1
                        papers[kind, pattern, width].add(x.key)
                if pattern in ("PGRHS", "PGR@HS"):
                    broader.append(
                        (
                            x.key,
                            order,
                            x.loc(where[0]),
                            pattern,
                            length,
                            x.loc(a),
                            x.loc(b),
                            int(x.at[a][0] == x.at[b][0]),
                            " ".join(f"{k}={x.loc(places[k])}" for k in pattern),
                        )
                    )
            qrows.append((x.key, order, x.refs(where), *vals))
        # Controls without the titles. One best span per record and pattern.
        for pattern in ("PHS", "PGR", "PGRHS", "PGR@HS"):
            if not set(pattern) <= labels:
                continue
            fit = shortest(e, pattern)
            if fit:
                length, a, b, places = fit
                for width in WIDTHS:
                    if length <= width:
                        groups[author + "/any"][pattern][width] += 1
                if pattern in ("PGRHS", "PGR@HS"):
                    broader.append(
                        (
                            x.key,
                            "-",
                            "-",
                            pattern,
                            length,
                            x.loc(a),
                            x.loc(b),
                            int(x.at[a][0] == x.at[b][0]),
                            " ".join(f"{k}={x.loc(places[k])}" for k in pattern),
                        )
                    )
    table("titles.csv", "id order positions " + " ".join(FAMILY), qrows)
    table("echoes.csv", "id order title pattern width start end one_paragraph terms", broader)
    sizes = {f"{kind}/{pat}/{n}": len(v) for (kind, pat, n), v in papers.items()}
    save("analogy.json", dict(base=counts, title_orders=titles_by_order, entries=groups, works=sizes))
    print(dict(counts), len(qrows), len(broader))


if __name__ == "__main__":
    main(*sys.argv[1:])
