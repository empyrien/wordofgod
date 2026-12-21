"""Validate the quoted spans word by word and flag them for future independent comparisons."""

from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby
import sys

from sentences import save, vector, value
from materials import load, cache, tokens, stable


def ranges(source, ids):
    starts = {}
    data = defaultdict(list)
    pars = defaultdict(list)
    for k, n, t in cache(source):
        if k not in ids:
            continue
        ws = tokens(t)
        starts[k, n] = len(data[k])
        data[k].extend(ws)
        pars[k].extend([n] * len(ws))
    return starts, data, pars


def warning_set(out):
    table = load(out / "citations.json")
    for label, t in table.items():
        for track in ("forward", "reverse", "isolated"):
            for row, x in enumerate(t[track], 1):
                yield f"{label}-{track}-{row}", x


def fold(t):
    return t.replace("شئ", "شيء")


def extensive(t):
    return fold(t).replace("بعرفنها", "بعرفانها")


def diffs(a, b):
    x, y = vector(a), vector(b)
    return [value(x), value(y)]


def measure(source, out):
    observations = list(warning_set(out))
    ids = {k for _, r in observations for k in r["ids"]}
    starts, data, pars = ranges(source, ids)
    check = Counter()
    warnings = defaultdict(list)
    spans = []
    nearby = []
    translated = defaultdict(list)
    for label, x in observations:
        k, h = x["ids"]
        single = "-isolated-" in label
        assert "-reverse-" not in label
        left, right = x["locations"]
        assert x["pieces"][0][:4] == left[:2] + right[:2]
        for pin, (n, u, m, v) in zip(x["ids"], [left, right]):
            for par in range(n, m + 1):
                warnings[pin, par].append(label)
            base = starts[pin, n] + u - 1
            assert starts[pin, m] + v - base == x["spans"][x["ids"].index(pin)]
        spans.append(
            [
                label,
                *x["ids"],
                *left,
                *right,
                int(x["kin"]),
                len(x["cue"]),
                x["n"],
                x["matched"],
                x["prefix"],
            ]
        )
        pu = qu = -1
        for z, (n, i, m, j, length) in enumerate(x["pieces"]):
            p, q = starts[k, n] + i - 1, starts[h, m] + j - 1
            a, b = data[k][p : p + length], data[h][q : q + length]
            assert a == b and len(a) == length
            check["verified_block_entries"] += 1
            check["verified_word_pair_entries"] += length
            if z:
                g = x["gaps"][z - 1]
                a, b = data[k][pu:p], data[h][qu:q]
                assert g["width"] == [len(a), len(b)]
                if "hashes" in g:
                    assert [stable(" ".join(w)) for w in (a, b)] == g["hashes"]
                if g["type"] == "test":
                    aa, bb = "".join(a), "".join(b)
                    assert diffs(aa, bb) == g["totals"]
                    one, two = fold(aa), fold(bb)
                    three, four = extensive(aa), extensive(bb)
                    if label.startswith("core-forward") and not x["kin"]:
                        translated["fold"].append((vector(one), vector(two)))
                        translated["wider"].append((vector(three), vector(four)))
                        if g["diff"] <= 5:
                            nearby.append(
                                dict(
                                    label=label,
                                    gap=z,
                                    ids=[k, h],
                                    paragraphs=[pars[k][pu], pars[h][qu]],
                                    width=g["width"],
                                    totals=g["totals"],
                                    words=[a, b],
                                    folded=diffs(one, two),
                                    wider=diffs(three, four),
                                    same_folded=one == two,
                                    same_wider=three == four,
                                )
                            )
            pu, qu = p + length, q + length
        assert (
            starts[k, left[2]] + left[3] == pu and starts[h, right[2]] + right[3] == qu
        )
        assert single or len(x["pieces"]) >= 3
        if x["prefix"]:
            assert data[k][pu : pu + x["prefix"]] == data[h][qu : qu + x["prefix"]]
    for k, records in groupby(sorted(warnings), key=lambda p: p[0]):
        check[k[:2] + "_records"] += 1
        check[k[:2] + "_paragraphs"] += len(list(records))

    def count(pairs):
        return dict(
            n=len(pairs),
            same=sum(a == b for a, b in pairs),
            equal_different=sum(a != b and value(a) == value(b) for a, b in pairs),
        )

    counts = {
        key: dict(raw=count(pairs), unique=count(set(pairs)))
        for key, pairs in translated.items()
    }
    assert len(nearby) == 35
    save(out / "variant-gaps.json", dict(checks=check, folds=counts, near=nearby))

    def tsv(file, head, rows):
        (out / file).write_text(
            "\t".join(head.split())
            + "\n"
            + "".join("\t".join(map(str, row)) + "\n" for row in rows),
            encoding="utf8",
        )

    tsv(
        "parallels.tsv",
        "run BB BH BB_p1 BB_word1 BB_p2 BB_word2 BH_p1 BH_word1 BH_p2 BH_word2 related cues blocks matched following",
        spans,
    )
    tsv(
        "overlap.tsv",
        "record paragraph runs",
        [[k, n, ",".join(refs)] for (k, n), refs in sorted(warnings.items())],
    )


if __name__ == "__main__":
    measure(*map(Path, sys.argv[1:]))
