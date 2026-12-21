"""Independent small-scale tests for eligibility, sort, ties, scoring and planted language."""

import numpy as np
from sentences import normalize, as_letters, vector, value, exclude, Unit
from reading import prepare, evaluate, MIN, SLOTS, SCOPES, positions
from read_streams import Pairs
from structures import checks as arithmetic


def baseline(rows, m, scope, direction, slot):
    ids = sorted(
        range(len(rows)), key=lambda i: (rows[i].total, i), reverse=bool(direction)
    )
    if scope == "inside":
        ids.sort(key=lambda i: rows[i].work)
    answers = []
    for i in range(len(rows) - 11):
        g = ids[i : i + 12]
        w = [rows[j].words[positions(rows[j])[slot]] for j in g]
        count = len(set(rows[j].work for j in g))
        if len(set(w)) < 8 or (count != 1 if scope == "inside" else count < 3):
            continue
        q = MIN
        for model in m.values():
            values = [model.weight(x, y) for x, y in zip(w, w[1:])]
            q = max(q, min(6 * sum(values[:5]), 5 * sum(values[5:])))
        answers.append((q, g))
    return answers


def replay(rows, models):
    values = np.array([r.total for r in rows])
    table = prepare(rows, models)
    maximum, records = evaluate(values[None, :], table, True)
    for record in records:
        a = baseline(
            rows,
            models,
            record["scope"],
            int(record["direction"] == "descending"),
            SLOTS.index(record["slot"]),
        )
        assert len(a) == record["eligible"]
        if a:
            peak, first = max(a, key=lambda t: t[0])
            assert peak == record["score"] and first == record["indices"]
            assert sum(v == peak for v, _ in a) == record["ties"]
        else:
            assert record["score"] is None and not record["indices"]
    for j, k in enumerate(SCOPES):
        assert maximum[0, j] == max(
            (r["score"] if r["score"] is not None else MIN)
            for r in records
            if r["scope"] == k
        )
    return records


def checks():
    arithmetic()
    assert exclude("a…b.") == "omission" and exclude("ب...") == "omission"
    assert exclude("٦.") == "numeral" and exclude("خ") == "unfinished"
    assert value(vector(as_letters("حقّ", "shadda"))) == 208
    assert value(vector(as_letters("حقّ", "written"))) == 108
    assert value(vector(as_letters("باب علم يد", "written"))) == 159
    assert value(vector(as_letters("ئؤ", "seat"))) == 2
    assert value(vector(as_letters("پ چ ژ گ ٴ", "written"))) == 33
    rng = np.random.default_rng(1826)
    probe = normalize("في قرية صغيرة جلس رجل عند النهر ينظر الي الماء ثم ذهب").split()
    assert len(probe) == 12 and len(set(probe)) == 12
    models = {k: Pairs() for k in ("ar", "fa")}
    for _ in range(30):
        models["ar"].add(probe)
        models["fa"].add(list(rng.permutation(probe)))
    rows = []
    for i in range(90):
        # Three works, each row with ties.
        w = tuple(rng.choice(probe, size=3))
        rows.append(
            Unit(
                "test",
                f"{i // 30}",
                i,
                1,
                "",
                "",
                w,
                vector("ا" * (i % 9 + 1)),
                "",
                True,
            )
        )
    replay(rows, models)
    planted = [
        Unit("test", "0", i, 1, "", "", (w,), vector("ا" * (i + 1)), "", True)
        for i, w in enumerate(probe)
    ]
    jumbled = [planted[i] for i in rng.permutation(12)]
    h = replay(jumbled, models)
    chosen = max((r for r in h if r["scope"] == "inside"), key=lambda r: r["score"])
    assert [jumbled[i].words[0] for i in chosen["indices"]] == probe
    assert chosen["direction"] == "ascending"
    print(
        "Independent window check, normalization, punctuation, ties, no eligible windows and a 12-word planted continuation passed."
    )


if __name__ == "__main__":
    checks()
