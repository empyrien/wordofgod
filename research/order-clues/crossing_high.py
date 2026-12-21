"""Separate run on excluded paragraphs containing the high hamza U+0674."""

from collections import Counter
import json
from pathlib import Path
import sys

from crossing import (
    read,
    family,
    tokens,
    ab,
    idx,
    val,
    HASHES,
    sha256,
    match,
    train,
    choose,
    write,
    structure,
    remainders,
    null,
)
from crossing_read import sheets

MARK = "\u0674"


def recovered(path):
    ab[MARK] = 1
    idx[MARK] = idx["ا"]
    val.cache_clear()
    corpus, skip = {}, Counter()
    for k, n, t in read(path):
        if k.startswith("BH") and family(k) == k and MARK in t:
            w = tokens(t)
            if all(val(x) > 0 for x in w):
                corpus[k, n] = w
            else:
                skip["other_unknown"] += 1
    return corpus, skip


def count_zero(corpus):
    hits = number = 0
    expected = 0.0
    for w in corpus.values():
        m = list(remainders(val(x) - x.count(MARK) for x in w))
        a = structure(w)
        number += m.count(0)
        hits += sum(m[j - 1] == 0 for j in a)
        expected += len(a) * m.count(0) / len(w)
    return dict(numeric=number, joint=hits, expected=expected, excess=hits - expected)


def run(mode, original, other, dest, packet):
    assert (
        tuple(sha256(Path(p).read_bytes()).hexdigest() for p in (original, other))
        == HASHES
    )
    dest.mkdir(exist_ok=True)
    if mode == "read":
        sheets(original, other, packet, dest, recovered, extend=True)
        return
    corpus, skip = recovered(original)
    if mode == "select":
        info, stats, candidates = match(corpus, dest)
        choose(corpus, candidates, train((original, other)), stats, dest)
        write(
            dict(
                eligible=info,
                excluded=skip,
                by_remainder=stats,
                zero_value=count_zero(corpus),
            ),
            dest / "crossing-counts.json",
        )
    elif mode == "keys":
        actual = json.loads((dest / "crossing-counts.json").read_text())[
            "by_remainder"
        ][0]
        null(corpus, dest, actual)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5]))
