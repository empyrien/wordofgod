"""Does a difference at the edge of a quotation point at another passage?
python3 -B second_source.py RAW OUT PRIVATE
"""

import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from numeral_advice import write
from qa.qapairs import grams, key

HOME = Path(__file__).resolve().parent
CONFIRMED = {"quote", "explanation"}


def fold(q):
    return tuple(x[2:] if x.startswith("ال") and len(x) >= 3 else x for x in q)


def ident(q):
    return tuple(q)


def read(raw, names):
    result = defaultdict(dict)
    for r in csv.reader((raw / "forms.tsv").open(), delimiter="\t"):
        if r and r[0] in names:
            result[r[0]][int(r[1])] = r[2:]
    return result


def get3(words, a, b, direction):
    # a,b 0-based half-open
    return tuple(words[b : b + 3]) if direction == "right" else tuple(words[max(0, a - 3) : a])


def digest(w):
    return sha256(" ".join(w).encode()).hexdigest()


def build(src, form):
    idx = defaultdict(list)
    for h, w in src.items():
        for i, g in enumerate(grams(form(w), 3)):
            if all(g):
                idx[g].append((h, i))
    return idx


def find(w, phrase):
    if len(phrase) < 4 or not all(phrase):
        return 0
    for n, q in enumerate(grams(w, 4), 1):
        if q == tuple(phrase):
            return n
    return 0


def look(text, p, j):
    rest = list(text[p][j:])
    for n in sorted(text):
        if len(rest) >= 60:
            break
        if n > p:
            rest.extend(text[n])
    return tuple(rest[:60])


def check(hits, labels, tgt, origin, allquotes):
    by = defaultdict(set)
    for a, b, h in allquotes:
        by[a, h].add(b)
    exact = [r for r in hits if r["kind"] == "exact"]
    for form, label in [(ident, "strict"), (fold, "bare")]:
        idx = build(origin, form)
        for direction in ["right", "left"]:
            for r in exact:
                p = r["pin"]
                h = int(r["paragraph"])
                c = r["code"]
                q = int(r["qa_paragraph"])
                a = int(r["start"]) - 1
                b = int(r["end"])
                i = int(r["qa_start"]) - 1
                j = int(r["qa_end"])
                w = tgt[p][h]
                v = origin[q]
                assert w[a:b] == v[i:j], (r, w[a:b], v[i:j])
                t = get3(w, a, b, direction)
                s = get3(v, i, j, direction)
                diff = (
                    "short"
                    if len(t) < 3
                    else ("after" if len(s) < 3 else ("same" if form(t) == form(s) else "variant"))
                )
                matches = idx.get(form(t), []) if diff in ("after", "variant") else []
                own = any(l == q for l, k in matches)
                ids = sorted({l for l, k in matches if l != q})
                other = pos = adjacent = back = forward = local = later = 0
                tok = ""
                before = ()
                after = ()
                # If the source paragraph is unique but the location is not, do not choose.
                if len(matches) == 1 and not own:
                    other, pos = matches[0]
                    x = pos
                    adjacent = int(abs(other - q) == 1)
                    after = origin[other][x + 3 : x + 7]
                    before = origin[other][max(0, x - 4) : x]
                    pos += 1
                    tail = look(tgt[p], h, b + 3 if direction == "right" else a)
                    forward = find(form(tail), form(after))
                    back = find(form(tail), form(before))
                    local = int(any(h < n <= h + 5 for n in by[p, other]))
                    later = int(any(n > h for n in by[p, other]))
                    tok = after[0] if after else "-"
                rec = [
                    c,
                    p,
                    h,
                    q,
                    labels[c],
                    label,
                    direction,
                    diff,
                    len(matches),
                    int(own),
                    len(ids),
                    other,
                    pos,
                    adjacent,
                    forward,
                    back,
                    local,
                    later,
                    digest(t),
                    digest(after) if after else "",
                ]
                review = [
                    c,
                    p,
                    h,
                    q,
                    labels[c],
                    label,
                    direction,
                    diff,
                    other,
                    pos,
                    " ".join(s),
                    " ".join(t),
                    " ".join(before),
                    " ".join(after),
                    tok,
                ]
                yield rec, review, b + 1 if direction == "right" else a - 2


def run(raw, o, d):
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)

    def ld(n):
        return list(csv.DictReader((HOME / "qa/out" / (n + ".csv")).open()))

    hits = ld("hits")
    lab = {r["code"]: r["decision"] for r in ld("labels")}
    assert len(lab) == len(hits)
    sources = {
        (r["pin"], int(r["paragraph"]), int(r["qa_paragraph"]))
        for r in hits
        if lab[r["code"]] in CONFIRMED
    }
    rawt = read(raw, {"BB00002"} | {r["pin"] for r in hits})
    tx = {p: {h: tuple(map(key, v)) for h, v in rows.items()} for p, rows in rawt.items()}
    qa = tx.pop("BB00002")
    rows = []
    notes = []
    tot = Counter()
    selected = defaultdict(dict)
    for a, b, x in check(hits, lab, tx, qa, sources):
        rows.append(a)
        notes.append(b)
        (
            c,
            p,
            h,
            q,
            decision,
            label,
            dr,
            diff,
            n,
            own,
            k,
            other,
            word,
            adj,
            fwd,
            bk,
            local,
            later,
            _,
            _,
        ) = a
        scope = "cited" if decision in CONFIRMED else "comparison"
        key1 = scope, label, dr
        for z, val in [
            ("total", True),
            ("new", diff == "variant"),
            ("after", diff == "after"),
            ("one_paragraph", not own and k == 1),
            ("unique", other > 0),
            ("remote", other > 0 and not adj),
            ("fwd", other > 0 and not adj and fwd),
            ("back", other > 0 and not adj and bk),
            ("also", other > 0 and not adj and local),
            ("later", other > 0 and not adj and later),
        ]:
            if val:
                tot[key1, z] += 1
        if scope == "cited" and other and not adj:
            selected[label, dr, p][h, x] = b[-1]

    def longest(a):
        return max([len(t.split()) for t in " ".join(a).split("-")] + [0])

    diag = []
    shown = []
    for (label, dr, p), z in sorted(selected.items()):
        stream = [z[k] for k in sorted(z)]
        seq = " ".join(stream)
        diag.append(
            [
                label,
                dr,
                p,
                len(z),
                longest(stream),
                " ".join(str(h) + "." + str(x) for h, x in sorted(z)),
                digest(stream),
            ]
        )
        shown.append([label, dr, p, seq])
    cols = "total new after one_paragraph unique remote fwd back also later"
    table = []
    for s in ("cited", "comparison"):
        for form in ("strict", "bare"):
            for side in ("right", "left"):
                key1 = (s, form, side)
                table.append([*key1, *[tot[key1, t] for t in cols.split()]])
    write(
        o,
        "second-scan",
        "code work target source decision form edge type matches same_source other_paras para2 at adjacent next4 previous4 later5 later triple_sha256 next_sha256",
        rows,
    )
    write(o, "second-counts", "scope form edge " + cols, table)
    write(o, "second-stream", "form edge work locations longest coordinates sha256", diag)
    write(
        d,
        "second-read",
        "code work target source decision form edge type para2 at original following before after output",
        notes,
    )
    write(d, "second-lines", "form edge work words", shown)
    assert any(
        a[1] == "BH00367" and a[2] == 16 and a[5:7] == ["bare", "right"] and a[11] == 1284
        for a in rows
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
