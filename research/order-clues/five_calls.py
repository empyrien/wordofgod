"""Score the registered local word calls, including the failed continuations."""

import sys
from hashlib import sha256
from pathlib import Path
from circle_text import conjunctions
from official_openings import parse
from mirror_verbs import passive
from stage import read
from number_lookup import write

HERE = Path(__file__).resolve().parent


def test(call, observed):
    forecast = call.split()
    assert len(forecast) == len(observed)
    checked = [int(x == y) for x, y in zip(forecast, observed)]
    return dict(
        proposed=forecast, actual=observed, match=checked, score=sum(checked), exact=all(checked)
    )


def book(parts):
    w = parts["BB00003", 4218]
    start = [i + 2 for i in range(len(w) - 1) if w[i : i + 2] == ["قد", "اراد"]]
    assert len(start) >= 3
    seen = [j for j in start[2:] if w[j] == "ان"][:3]
    loc = [i + 2 for i in seen]
    row = [w[x - 1] for x in loc] + [None] * (3 - len(loc))
    contextual = {}
    for line, ids in [
        (4208, (4, 12, 20, 28, 36)),
        (4212, (74, 76, 78, 80, 82)),
        (4217, (5, 11, 17, 23, 29, 39, 41, 43, 45, 47)),
        (4218, (13, 22)),
    ]:
        contextual[line] = [[i, parts["BB00003", line][i - 1]] for i in ids]
    assert [s for _, s in contextual[4208]] == "معروفا محبوبا موصوفا مقصودا معبودا".split()
    return dict(
        context=contextual,
        after=[j + 1 for j in start],
        loc=loc,
        calls={
            "six": test("يحبب يقصد يعبد", row),
            "contract": test("يحب يقصد يعبد", row),
            "negative": test("يسم يحبب يقصد", row),
            "other": test("يحبب يعبد يقصد", row),
        },
    )


def finish(w, first):
    # first is the 1-based position of beloved.
    assert [passive(w[first - 1 + 3 * i])[0] for i in range(3)] == ["حبب", "قصد", "عبد"]
    head = first - 1 + 6
    following = [(i + 1, w[i]) for i in range(head + 1, len(w)) if passive(w[i])[0]]
    pitch = [w[j] if j < len(w) else None for j in range(head + 3, head + 10, 3)]
    actual = [v for _, v in following[:3]]
    actual += [None] * (3 - len(actual))

    def strip(items):
        return [passive(s)[0] if s else None for s in items]

    out = dict(
        start=first,
        ending=w[head],
        next=following[:3],
        at_three=pitch,
        continuation=test("حمد عرف وصف", strip(actual)),
        spacing=test("حمد عرف وصف", strip(pitch)),
    )
    if actual[0] and passive(actual[0])[0] == "حمد":
        idx = following[0][0]
        out["after_praise"] = test("من يحمدك", w[idx : idx + 2])
        out["after_praise_three"] = test(
            "عرف وصف", strip([w[j] if j < len(w) else None for j in (idx + 2, idx + 5)])
        )
    return out


def main(path, xhtml):
    anchors = {
        "BH02622": (3, 59, "428636564", 147),
        "BH00155": (4, 92, "534037046", 300),
        "BB00011": (189, 70, None, None),
    }
    pp = {
        (k, n): conjunctions(s).split()
        for k, n, s in read(path)
        if k in anchors or (k == "BB00003" and 4208 <= n <= 4218) or (k == "BB00096" and n == 22)
    }
    verb = book(pp)
    data = list(parse(xhtml))
    other = {}
    for k, (n, i, uid, j) in anchors.items():
        primary = finish(pp[k, n], i)
        r = dict(paragraph=n, pi=primary)
        if uid:
            published = next(list(zz[ids.index(uid)]) for ids, zz in data if uid in ids)
            assert (
                published[j - 1 : j - 1 + len(pp[k, n]) - i + 1] == pp[k, n][i - 1 :]
                or published[j - 1 : j + 23] == pp[k, n][i - 1 : i + 23]
            )
            r["id"] = uid
            r["official"] = finish(published, j)
            r["same_first_seven"] = published[j - 1 : j + 6] == pp[k, n][i - 1 : i + 6]
        other[k] = r
    model = [
        (i + 1, w)
        for i, w in enumerate(pp["BB00096", 22])
        if i >= 44 and i <= 82 and w.startswith("م")
    ]
    return dict(
        sha256=sha256(Path(xhtml).read_bytes()).hexdigest(), book=verb, model=model, closing=other
    )


if __name__ == "__main__":
    write(main(sys.argv[1], sys.argv[2]), sys.argv[3])
