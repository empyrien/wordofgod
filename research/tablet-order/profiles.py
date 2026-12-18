"""Strip away every payload word before the ordering and route coverage calculations."""

from materials import index, documents, family, save, load
from collections import Counter
import sys


def prep(cache, coll, out):
    docs = documents(cache, coll)
    inv = index(docs)
    info = {}
    for k, d in docs.items():
        info[k] = dict(
            group=family(k),
            part=d.part,
            len=d.length,
            letters=d.letters,
            code=d.code,
            extract=d.marked,
            runs=[
                (r.p, r.a, r.b, r.pron, r.titles, len(d.paragraphs[r.p]))
                for r in d.runs
            ],
        )
    save(out, dict(inv=inv, info=info))


def groups(path):
    d = load(path)
    return d["inv"], d["info"]


def first(v):
    return [t for *_, ts, n in v["runs"] for t in ts]


def usage(docs):
    return dict(
        records=len(docs),
        with_names=sum(bool(z["runs"]) for z in docs.values()),
        runs=sum(len(z["runs"]) for z in docs.values()),
        run_lengths=dict(
            sorted(Counter(len(r[4]) for z in docs.values() for r in z["runs"]).items())
        ),
        with_slots=sum(len(first(z)) >= 11 for z in docs.values()),
        distinct_eleven=sum(len(set(first(z))) >= 11 for z in docs.values()),
    )


if __name__ == "__main__":
    prep(*sys.argv[1:])
