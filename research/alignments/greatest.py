"""Locate a quotation and count each exact suffix of two comparable title lists."""

from collections import defaultdict, Counter
from pathlib import Path
import sys

from six_orders import sets
from nineteen_titles import STOP, NAME, segments
from sentences import save, stable
from materials import family
from two_scales import num

WORKS = ("BB00171", "BH00033")
BLOCK = {family(k) for k in WORKS}
SEVEN = tuple("الارفع الامنع الاعز الاجل الاجمل الاعلي الابهي".split())
SIX = SEVEN[:1] + SEVEN[2:]
TAIL = SIX[1:]
REVERSE = TAIL[-2:][::-1]
SEARCH = {
    **{str(i): SEVEN[-i:] for i in range(2, 8)},
    "quoted": SIX,
    "reverse": REVERSE,
}
assert len(set(SEARCH.values())) == 8


def seek(rows):
    loc = defaultdict(list)
    sequences = Counter()
    for k, n, t in rows:
        if "الاعلي" not in t or "الابهي" not in t:
            continue
        w = t.split()
        # Only the two endings matter, so there is no need to build every shorter string.
        for i, word in enumerate(w):
            if word not in (SIX[-1], SIX[-2]) or i == 0:
                continue
            if tuple(w[i - 1 : i + 1]) not in (SIX[-2:], REVERSE):
                continue
            start = i - 1
            while (
                start > 0
                and len(w[start - 1]) > 2
                and w[start - 1].startswith("ال")
                and w[start - 1] not in STOP
            ):
                start -= 1
            end = i + 1
            while (
                end < len(w)
                and len(w[end]) > 2
                and w[end].startswith("ال")
                and w[end] not in STOP
            ):
                end += 1
            cue = w[start - 1] if start > 0 and w[start - 1] in NAME else None
            if end - start >= 3:
                assert (start, tuple(w[start:end])) in list(segments(w, STOP))
            for lab, target in SEARCH.items():
                j = i - len(target) + 1
                if j < 0 or tuple(w[j : i + 1]) != target:
                    continue
                loc[lab].append(
                    dict(
                        k=k,
                        p=n,
                        at=j + 1,
                        start=start + 1,
                        end=end,
                        cue=cue,
                        begins=j == start,
                        ends=i + 1 == end,
                        known=family(k) in BLOCK or k == "additional-tablets-bahaullah",
                        digest=stable(" ".join(w[start:end])),
                    )
                )
                sequences[lab] += 1
    return {
        key: dict(
            terms=len(part),
            n=sequences[key],
            sites=loc[key],
            works=len({row["k"] for row in loc[key]}),
            fresh=sum(not row["known"] for row in loc[key]),
            has_cue=sum(bool(row["cue"]) for row in loc[key]),
            after_cue=sum(row["begins"] and bool(row["cue"]) for row in loc[key]),
        )
        for key, part in SEARCH.items()
    }


def validate():
    example = seek(
        [
            ("x", 1, "اسمك " + " ".join(SEVEN)),
            ("y", 2, "باسمك " + " ".join(SIX)),
            ("z", 3, " ".join(REVERSE)),
        ]
    )
    assert example["reverse"]["n"] == 1
    assert all(example[str(a)]["n"] == 2 for a in range(2, 6))
    assert example["6"]["after_cue"] == 0 and example["7"]["after_cue"] == 1
    assert example["quoted"]["n"] == 1 and example["5"]["has_cue"] == 2
    assert example["7"]["sites"][0]["end"] == 8


def run(folder, original, related, path):
    validate()
    result = {name: seek(rows) for name, rows in sets(folder, original, related, path)}
    assert any(z["k"] == WORKS[0] and z["p"] == 12 for z in result["BB"]["7"]["sites"])
    assert any(
        z["k"] == WORKS[1] and z["p"] == 79 for z in result["BH"]["quoted"]["sites"]
    )
    assert any(z["p"] == "128315354" for z in result["BRL"]["quoted"]["sites"])
    return dict(
        titles={key: list(part) for key, part in SEARCH.items()},
        values={key: [num(a[2:]) for a in part] for key, part in SEARCH.items()},
        sources=result,
    )


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "greatest.json", run(*sys.argv[1:5]))
