"""Measure the contribution of the internal noun in the four prayers, with the alphabet held out of the vote."""

from paired import Path, sys, c, words, slots

LIGHTS = {"BB00227": 3, "BB00181": 2, "BB00212": 2, "BB00254": 2}
EXPECTED = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
GAP = "□"
FOLD = str.maketrans("أإآٱى", "ااااي")


def take(seq, connectors=("و",)):
    middle = next(i for i, t in enumerate(seq) if t in ("كل", "وكل"))
    last = max(i for i, t in enumerate(seq) if t in ("كله", "كلها") and i > middle)
    mod = middle - 1 - int(seq[middle - 1] in connectors)
    heads = {i: form for form in ("ب", "من") for i, t in slots(seq, form) if t == "A"}
    first = mod - 1
    prefix = heads.get(first)
    A = seq[first][int(prefix == "ب") :] if prefix else ""
    mid = seq[middle + 1]
    M = mid if len(mid) >= 3 and mid.endswith("ك") else ""
    B = seq[last - 1][1:] if (last - 1, "B") in slots(seq, "ب") else ""
    return dict(
        first_pos=first + 1,
        first_token=seq[first],
        prefix=prefix or "",
        middle_pos=middle + 2,
        middle_token=mid,
        end_pos=last,
        end_token=seq[last - 1],
        A=A,
        M=M,
        B=B,
        old=seq[last - 1][1:2] or GAP,
    )


def vote(a, m, b):
    return next((ch for ch in (a, m, b) if ch != GAP and (a, m, b).count(ch) >= 2), GAP)


def rotate(s, i):
    return s[i:] + s[:i]


def score(s):
    good = sum(x == y for x, y in zip(s, EXPECTED))
    return dict(
        text=s, correct=good, wrong=len(s) - good - s.count(GAP), gaps=s.count(GAP)
    )


def measure(rows, fold):
    def letters(key):
        s = "".join(r[key][0] if r[key] else GAP for r in rows)
        return s.translate(FOLD) if fold else s

    a, m, b, old = map(letters, ("A", "M", "B", "old"))

    def read(i):
        return "".join(map(vote, a, rotate(m, i), b))

    ends = "".join(x if x == y else GAP for x, y in zip(a, b))
    scored = {
        k: score(s)
        for k, s in zip(
            ("A", "M", "B", "old", "ends", "vote"), (a, m, b, old, ends, read(0))
        )
    }
    controls = [score(read(i))["correct"] for i in range(1, len(m))]
    return dict(
        scores=scored,
        displacements=controls,
        as_good=sum(x >= scored["vote"]["correct"] for x in controls),
        independent_two=sum(
            len(
                {
                    r[k]
                    for k in ("A", "M", "B")
                    if r[k] and (r[k][0].translate(FOLD) if fold else r[k][0]) == val
                }
            )
            >= 2
            for r, val in zip(rows, read(0))
            if val != GAP
        ),
        rescue=[i for i, (x, y) in enumerate(zip(ends, read(0)), 1) if x != y],
        gain_over_old=[
            i
            for i, (x, y, z) in enumerate(zip(old, read(0), EXPECTED), 1)
            if x != z and y == z
        ],
        loss_from_old=[
            i
            for i, (x, y, z) in enumerate(zip(old, read(0), EXPECTED), 1)
            if x == z and y != z
        ],
    )


def data(folder):
    valid = c.inv.catalog(folder)
    records = {}
    for name in c.OLD["sha256"]:
        if name.startswith("original-"):
            for leaf, e, tf in c.archive(folder, c.OLD, name):
                pin = leaf.removesuffix(".txt")
                if pin in LIGHTS:
                    assert pin in valid and pin not in records
                    records[pin] = c.inv.paragraphs(tf.extractfile(e).read())
    assert set(records) == set(LIGHTS)
    return records


def run(folder, out):
    raw = data(folder)
    out.mkdir(exist_ok=True, parents=True)
    results = {}
    detail = []
    for k, i in LIGHTS.items():
        rows = []
        for j in range(28):
            row = take(words(raw[k][i + j - 1]))
            row.update(
                pin=k,
                paragraph=i + j,
                row=j + 1,
                expected=EXPECTED[j],
                vote=vote(*(row[key][:1] or GAP for key in ("A", "M", "B"))),
            )
            rows.append(row)
        detail.extend(rows)
        results[k] = {
            key: measure(rows, f) for key, f in (("keyboard", False), ("folded", True))
        }
        for key, v in results[k].items():
            print(
                k,
                key,
                {
                    n: (d["correct"], d["wrong"], d["gaps"])
                    for n, d in v["scores"].items()
                },
                v["as_good"],
                v["independent_two"],
                v["rescue"],
            )
    c.save(out / "three.json", results)
    c.write(out / "three.csv", detail)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
