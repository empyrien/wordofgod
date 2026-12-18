"""Recount the main results directly from the archived coordinates, standard library only."""

from collections import Counter, defaultdict
from pathlib import Path
import json
import gzip

HERE = Path(__file__).resolve().parent


def read(filename):
    blob = (HERE / filename).read_bytes()
    return json.loads(gzip.decompress(blob) if filename.endswith(".gz") else blob)


def main():
    names = {
        19 * (u - 1) + g: title
        for u, g, n, title, *_ in read("../last-gate/key.json")["chart"]
    }
    counts = Counter(names.values())
    unique = {i for i, s in names.items() if counts[s] == 1}
    assert len(names) == 361 and len(unique) == 349
    assert [names[i] for i in (9, 28, 6, 25, 47)] == [
        "اجمل",
        "اعلي",
        "ابهي",
        "اعدل",
        "اخبر",
    ]
    screen = read("screen.json.gz")
    (cue,) = [r for r in screen["rows"] if r["place"][4] == "title"]
    assert cue["place"][:3] == [31, 139, 45] and cue["hit"] == "BH00033"
    cases = read("outcomes.json.gz")["old"]["cases"]["BB-title"]
    answers = [d["wide"][0][1] for k, n, i, d in cases if d["wide"]]
    assert (
        len(cases),
        len(answers),
        answers.count("الاعظم"),
        answers.count("الاعلي"),
    ) == (13, 10, 5, 0)
    formulas = read("formulas.json.gz")["previous"]["sites"]
    assert Counter(row[-1] for row in formulas["BH/ala-horizon"]) == {
        "الابهي": 8,
        "الاسمي": 1,
    }
    assert (
        len(formulas["BH/next"]) == 1192
        and sum(r[-1] == "الابهي" for r in formulas["BH/next"]) == 469
    )
    wit = read("witness.json.gz")
    assert len(wit["variants"]) == 96
    for v, _ in wit["variants"]:
        s = list(filter(bool, v))
        assert s[:4] == [10, 28, 6, 28]
        for j in (3, 7, 13):
            if j < len(s):
                assert s[j - 1] + 19 in unique and s[j - 1] + 19 not in s
    totals = defaultdict(Counter)
    seq = read("slots.json.gz")["works"]
    for k, tokens in seq.items():
        z = totals[k[:2]]
        z["works"] += 1
        assert 4 <= len(tokens) <= 19
        for j, (r, t) in enumerate(zip(tokens, tokens[1:]), 1):
            x, y = r[2], t[2]
            if x + 19 not in unique:
                continue
            group = "boundary" if j in (3, 7, 13) else "other"
            z[group] += 1
            z[group + " hits"] += int(x + 19 == y)
    for k, w, n, b, h in [("BH", 2041, 2803, 9433, 2), ("BB", 171, 272, 1035, 3)]:
        z = totals[k]
        assert (
            z["works"],
            z["boundary"],
            z["boundary hits"],
            z["other"],
            z["other hits"],
        ) == (w, n, 0, b, h)
        print(k, dict(z))
    assert [r[2] for r in seq["BH00996"]][:6] == [28, 24, 12, 10, 29, 6]
    assert [(r[0], r[-1]) for r in read("extra.json.gz")["more"]["rows"]] == [
        (33, "الاعلي"),
        (38, "الاولي"),
        (45, "الابهي"),
        (51, "الاعلي"),
    ]
    print("Saved coordinates and counts agree. Page readings require separate review.")


if __name__ == "__main__":
    main()
