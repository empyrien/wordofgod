"""Compare the five prespecified conventions for numbers supplied with expressions."""

from collections import Counter
from pathlib import Path
import sys
import re
import gzip
import json
from switches import profile, val, family, ab, write
from switch_audit import keep, records, paragraphs, normalize

CASE = re.compile(r"(?<!\d)(\d+(?:\s+\d+)*)\s*\[([^\[\]]*)\]")
BRACKETS = re.compile(r"\[[^\[\]]*\]")
OUTSIDE = re.compile(r"(?<!\S)[وف]?[بلك]?(?:ال)?عدد (?:اسم )?([^\s\d]+) (\d+)(?!\S)")
LABELS = ("ordinary", "middle", "small", "different", "double")


def row(k, n, i, name, tokens):
    s = keep(name)
    s = re.sub(r"[\s\d]", "", s)
    bare = s.replace("ّ", "")
    target = sum(tokens)
    values = None
    if bare and set(bare) <= ab.keys() and not s.startswith("ّ") and "ّّ" not in s:
        values = profile(bare) + [
            val("".join(dict.fromkeys(bare))),
            val(re.sub("(.)ّ", r"\1\1", s)),
        ]
        assert values[0] == val(bare)
    return [k, n, i, s, tokens, target, values]


def collect(folder):
    bracket, external = [], []
    for k, _, raw in records(folder, "BH"):
        for n, t in enumerate(paragraphs(raw), 1):
            if not re.search(r"\d", t):
                continue
            for i, m in enumerate(CASE.finditer(t), 1):
                r = row(k, n, i, m[2], list(map(int, m[1].split())))
                assert normalize(m[2]).replace(" ", "") == r[3].replace("ّ", "")
                bracket.append(r)
            if "عدد" in normalize(t):
                # Mask bracket contents with a barrier so adjacency is preserved.
                plain = keep(BRACKETS.sub(" ٠ ٠ ", t))
                for i, m in enumerate(OUTSIDE.finditer(plain), 1):
                    if m[2] == "0":
                        continue
                    external.append(row(k, n, i, m[1], [int(m[2])]))
    return bracket, external


def summarize(rows):
    def counts(v):
        return {
            "n": len(v),
            **{k: sum(r[-1][j] == r[-2] for r in v) for j, k in enumerate(LABELS)},
        }

    def double(v):
        return dict(
            occurrences=counts(v),
            combinations=counts(list({(r[3], r[-2]): r for r in v}.values())),
        )

    def measures(v):
        valid = [r for r in v if r[-1]]
        return dict(
            total=len(v),
            eligible=double(valid),
            shadda=double([r for r in valid if r[-1][4] != r[-1][0]]),
            repeated=double([r for r in valid if r[-1][3] != r[-1][0]]),
        )

    rep = [r for r in rows if r[0] == family(r[0])]
    return dict(
        all=measures(rows),
        representatives=measures(rep),
        less_names=measures(
            [r for r in rep if not re.search("الله|محمد", r[3].replace("ّ", ""))]
        ),
        less_totals=measures([r for r in rep if r[-2] not in (9, 66, 75)]),
        ineligible=Counter(r[3] for r in rows if not r[-1]),
    )


def study(folder, out):
    bracket, external = collect(folder)
    assert len(bracket) == 1401
    data = dict(
        bracket=summarize(bracket),
        external=summarize(external),
        external_locations=external,
    )
    write(out / "switch-benchmark.json", data)
    with (
        open(out / "switch-glosses.json.gz", "wb") as f,
        gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g,
    ):
        g.write(json.dumps(bracket, ensure_ascii=False, separators=(",", ":")).encode())
    print(data["bracket"]["representatives"])
    print("Outside", len(external), external[:7])


if __name__ == "__main__":
    study(Path(sys.argv[1]), Path(sys.argv[2]))
