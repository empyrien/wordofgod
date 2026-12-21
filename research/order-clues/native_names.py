"""Can the two titles be restored if neither is supplied? Earlier known-answer case only."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv, sys, json
from stage import ROOT, normalize
from circle_text import NAMES, NAMES_PI, HEADER
from native_calls import SPELLINGS, FIRST, SECOND, FILL, vocabulary
from positions import val
from number_lookup import write


def digest(w):
    return sha256(w.encode()).hexdigest()


def external(folder):
    data = {}
    for tag, n, src in [
        ("hadti", 99, "https://sunnah.com/tirmidhi:3507"),
        ("hadib", 102, "https://sunnah.com/ibnmajah:3861"),
    ]:
        w = normalize((Path(folder) / (tag + ".txt")).read_text(encoding="utf8")).split()
        assert len(w) == n and w[0] == "الله" and all(val(t) > 0 for t in w)
        multi = {normalize(u) for u in ["مالكالملك", "ذوالجلالوالإكرام", "ذوالقوة"]}
        data[tag] = dict(source=src, normalized=[[digest(t), val(t), t in multi] for t in w])
    return data


def solvers(book):
    out = {}
    by = defaultdict(list)
    for key, (n, _) in book.items():
        by[n].append(key)
    for lead in (False, True):
        for last in SPELLINGS:
            delta = 2 * val("علي") + val(FILL) - val(last)
            if lead:
                delta += 3 * val("و")
            answers = []
            for i, (u, (x, m)) in enumerate(book.items(), 1):
                for v in by.get(3 * x + delta - val("و"), []):
                    j = next(j for j, r in enumerate(book, 1) if r == v)
                    answers.append([i, j, x, book[v][0], m or book[v][1]])
            out[("w_" if lead else "") + last] = dict(
                n=len(answers),
                found=bool(
                    digest(FIRST) in book
                    and digest(SECOND[1:]) in book
                    and 3 * val(FIRST) + delta == val(SECOND)
                ),
                candidates=answers[:24],
                multi=sum(r[-1] for r in answers),
            )
    return dict(size=len(book), equations=out)


def run(cache, path):
    db = json.loads(Path(path).read_bytes())
    _, bh = vocabulary(cache)
    bh_hash = {digest(s) for s in bh}
    banks = {k: {h: (v, m) for h, v, m in row["normalized"]} for k, row in db.items()}

    def add(label, ls):
        t = sorted({normalize(v).replace(" ", "") for v in ls if v})
        assert all(val(v) > 0 for v in t)
        banks[label] = {digest(v): (val(v), False) for v in t}

    add("BH", bh)
    records = list(csv.DictReader((ROOT / "two-names" / "names.csv").open(encoding="utf8")))
    assert len(records) == 361
    allwords = set()
    for col in ["opening", "noun", "closing_1", "closing_2", "closing_3", "union"]:
        terms = {r[col] for r in records if r[col]} if col != "union" else allwords
        allwords.update(terms)
        add(col + "_direct", terms)
        add(col + "_article", {"ال" + t for t in terms})
        add(col + "_either", terms | {"ال" + t for t in terms})
    for label, words in [("n19", NAMES), ("n19PI", NAMES_PI), ("ch59", HEADER)]:
        add(label, {"ال" + s if s != "الله" else s for s in words})
    out = {}
    for name, bank in banks.items():
        out[name] = dict(
            all=solvers(bank),
            attested=solvers({k: v for k, v in bank.items() if k in bh_hash}),
            restored_in_context=[
                [s, sorted(bh[s])[:2], val(s)] for s in sorted(bh) if digest(s) in bank
            ],
        )
    return out


if __name__ == "__main__":
    if sys.argv[1] == "register":
        write(external(sys.argv[2]), sys.argv[3])
    else:
        write(run(sys.argv[1], sys.argv[2]), sys.argv[3])
