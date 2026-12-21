"""Inspect one fluent reading and one fluent control without amending the text."""

from itertools import accumulate
from hashlib import sha256
from collections import Counter
from pathlib import Path
import sys

from read_screen import load
from number_lookup import write
from official_openings import parse, SOURCE, DIGEST
from intact_spans import library, cuts
from intact_middle import inherited, PERMS


HERE = Path(__file__).resolve().parent


def examine(w, ps, offset, expected, name, alternative):
    spans, possible = cuts(w, ps, 1)
    s = spans[offset : offset + 6]
    assert len(s) == 6
    bits = tuple(w[a:b] for a, b in s)
    assert [" ".join(t) for t in bits] == expected
    m = inherited(bits, [w[a - 1] for a, _ in s], [w[b] for _, b in s])
    counts = Counter(zip(w[:-1], w[1:]))

    def test(order):
        q = [bits[x] for x in order]
        text = " ".join(v for p in q for v in p)
        return dict(
            order=[int(x + 1) for x in order],
            digest=sha256(text.encode()).hexdigest(),
            inherited=[bool(m[i, j]) for i, j in zip(order, order[1:])],
            adjacent_counts=[counts[a[-1], b[0]] for a, b in zip(q, q[1:])],
        )

    return dict(
        source=name,
        available=possible,
        pieces=len(spans),
        position=[(a + 1, b) for a, b in s],
        flank_pairs=[(w[a - 1], w[b]) for a, b in s],
        omitted=[b - a for (_, a), (b, _) in zip(s, s[1:])],
        observed=test(range(6)),
        comparison=test(alternative),
    )


def run(paths, official):
    rec = {k: (w, ps) for k, w, ps, _ in library(paths, {"BB00353", "BH00690"})}
    target = next(
        v
        for v in load(HERE / "intact-middle.json")["panels"]["1BH"]["leading"]
        if v["pin"] == "BH00690"
    )
    alt = PERMS[target["alternative"]]
    assert list(alt) == [0, 2, 3, 4, 1, 5]
    terms = (
        "لابد|مشرف وفائز شوند اينست|اگر|يك ان عنايت وفيض او از|اين ظهورات عز احديه|زيرا".split(
            "|"
        )
    )
    bh = examine(*rec["BH00690"], 0, terms, "BH00690", alt)
    ids, p = next((ids, t) for ids, t in parse(official) if "134803004" in ids)
    assert ids == ["134803003", "134803004", "134803005"] and [len(t) for t in p] == [1, 914, 18]
    body = p[1] + p[2]
    pi = rec["BH00690"][0]
    assert tuple(v.replace("ٴ", "") for v in pi) == body
    official_reading = examine(
        body, [0, len(p[1]), len(body)], 0, terms, "134803004 and 134803005", alt
    )
    including = examine(
        p[0] + body,
        list(accumulate([0] + [len(t) for t in p])),
        0,
        terms,
        "all three paragraphs",
        alt,
    )
    for k in ["position", "flank_pairs", "omitted", "observed", "comparison"]:
        assert bh[k] == official_reading[k]
        if k != "position":
            assert bh[k] == including[k]
    prayer = "احيتني ولذا الهمتني باني اقول انك|انت جمالي وانك|انت جلالي وانك|انت بهائي وانك|انت كلامي وانك|انت مقامي وانك".split(
        "|"
    )
    bb = examine(*rec["BB00353"], 6, prayer, "BB00353", list(reversed(range(6))))
    a, b = bb["position"][0][0], bb["position"][-1][1]
    w = rec["BB00353"][0][a - 1 : b]
    assert sum(t == "انت" for t in w) == 10
    dedup = [v for i, v in enumerate(w) if not (i and v == w[i - 1] == "انت")]
    assert " ".join(dedup) == " ".join(prayer)
    assert all(bb["observed"]["inherited"]) and not any(bh["comparison"]["inherited"])
    for doc, items in [
        ("intact-review.json", [(bb, "BB00353.7", "reverse")]),
        ("middle-review.json", [(bh, "BH00690.1", "alternative")]),
    ]:
        rows = load(HERE / doc)["rows"]
        for q, k, alt_label in items:
            for name, l in [("observed", "reading"), ("comparison", alt_label)]:
                t = next(t for t in rows if t["case"] == k and t["kind"] == l)
                assert t["sha256"] == q[name]["digest"]
    return dict(
        BB=bb,
        BH=bh,
        BRL=official_reading,
        BRL_with_heading=including,
        differences=[i + 1 for i, (s, t) in enumerate(zip(pi, body)) if s != t],
        url=SOURCE,
        sha256=DIGEST,
        note="Adjacent counts also include pairs across a paragraph boundary within this work. Inherited edges use the two physical neighbours only. Control orders are diagnostic, not text quoted from the author.",
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
