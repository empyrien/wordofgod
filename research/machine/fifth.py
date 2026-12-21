"""Two named endpoints, the fifth figure and the seven original shares."""

import json
import sys
import hashlib
from pathlib import Path
from scope import HERE, tokens, records, paragraphs, numbers, val, operand
from switches import read, family, HASHES


def scan(cache):
    assert hashlib.sha256(Path(cache).read_bytes()).hexdigest() == HASHES[0]
    out = dict(BB=[], BH=[])
    for k, n, s in read(cache):
        if k != family(k) or "علم" not in s or "مقت" not in s:
            continue
        w = s.split()
        for a, t in enumerate(w):
            if t not in ("علم", "العلم"):
                continue
            for b in range(a + 1, len(w)):
                if w[b] not in ("مقت", "المقت"):
                    continue

                def lead(i):
                    return w[i - 1] if i else ""

                out[k[:2]].append([k, n, a + 1, b + 1, b - a - 1, lead(a), lead(b)])
    return out


def test(folder, cache):
    source = json.loads((HERE.parent / "abjad-weights/table.json").read_text())
    nums = source["rows"]
    assert (
        hashlib.sha256(json.dumps(nums, separators=(",", ":")).encode()).hexdigest()
        == source["numeric_sha256"]
    )
    cells = json.loads((HERE.parent / "abjad-weights/name-results.json").read_text())[
        "cells"
    ]

    def line(r):
        v = [c["prediction"] for c in cells if c["row"] == r]
        assert len(v) == 11
        return v

    base = numbers()["base"]
    p = paragraphs(next(r for k, _, r in records(folder, "BB") if k == "BB00005"))
    w = tokens(p[1150])
    assert "المواريث" in tokens(p[1149])
    assert "من غير ان تحسبن الالف واللام" in " ".join(w)
    assert "تسعه عشر اسماء" in " ".join(w)
    cues = [operand(w, i) for i, t in enumerate(w) if t == "عدد"]
    assert [r["operand"] for r in cues] == ["بهاج", "علم", "مقت"]
    first, last = [r["modes"]["scope"] for r in cues[1:]]
    assert [first, last] == [140, 540]
    pi = []
    for i in range(1, 20):
        q = tokens(p[1507 + i])
        raw = [int(t) for t in q if t.isdecimal()]
        names = [t for t in q[2:] if t.isalpha() and t != "والعشر"]
        if i == 1:
            names = "".join(names).split("يا")[1:]
        if i == 19:
            names = names[:10] + ["".join(names[10:])]
        assert len(raw) == len(names) == (5 if i == 10 else 11)
        # After the tenth block, PI's first five digits follow word order.
        # The lower six are still reversed. See between.md for the audit.
        upper = raw[:5][::-1] if i <= 10 else raw[:5]
        printed = upper + raw[5:][::-1]
        pi.append(
            dict(
                figure=i,
                paragraph=i + 1508,
                names=names,
                figures=printed,
                values=[val(t) for t in names],
            )
        )
    target = pi[4]
    assert target["figures"] == nums[4] and target["values"] == line(5)
    assert (target["names"][0], target["names"][-1]) == ("علم", "مقت")
    assert target["figures"] == [v * 5 for v in base]
    controls = []
    for a in (0, 4):
        for b in (10, 5):
            for left in (first, first + 31):
                for right in (last, last + 31):

                    def select(data):
                        return [
                            j
                            for j, r in enumerate(data, 1)
                            if len(r) > b and r[a] == left and r[b] == right
                        ]

                    controls.append(
                        dict(
                            columns=[a + 1, b + 1],
                            requested=[left, right],
                            ideal=select([[j * t for t in base] for j in range(1, 20)]),
                            transcribed=select(nums),
                            names=select([line(i) for i in range(1, 20)]),
                            pi=select([t["figures"] for t in pi]),
                        )
                    )
    check = json.loads((HERE / "scope-checks.json").read_text())["scale"]["BH00001"]
    shares = check["targets"]
    assert shares == [m[1]["scope"] for m in check["shares"]]
    assert nums[4][4:][::-1] == shares

    def occurrences(rows):
        return [
            [i, j + 1, j + 7, d]
            for i, r in enumerate(rows, 1)
            for j in range(len(r) - 6)
            for d in (1, -1)
            if r[j : j + 7][::d] == shares
        ]

    return dict(
        controls=controls,
        base=base,
        pi=pi,
        first=[i for i, r in enumerate(nums, 1) if r[0] == first],
        last=[i for i, r in enumerate(nums, 1) if r[-1] == last],
        perfect_products=[
            i for i, r in enumerate(nums, 1) if r == [t * i for t in base]
        ],
        name_disagreements=[
            j + 1
            for j, (a, b) in enumerate(zip(target["figures"], target["values"]))
            if a != b
        ],
        shares=shares,
        locations=occurrences(nums),
        pi_locations=occurrences([t["figures"] for t in pi]),
        names_locations=occurrences([line(i) for i in range(1, 20)]),
        ordered_pairs=scan(cache),
    )


def run(folder, cache, out):
    data = test(folder, cache)
    print({k: v for k, v in data.items() if k not in ("pi", "controls")})
    print(
        [
            r
            for r in data["controls"]
            if any(r[m] for m in ["ideal", "transcribed", "names", "pi"])
        ]
    )
    (out / "fifth.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
