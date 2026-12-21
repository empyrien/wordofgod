"""Open the answers only after checking all positions and all committed forecasts."""

from collections import Counter
from math import comb
from corpus import HERE, read, write, save
from measure import BOTH
from freeze import args, build

BINARY = {
    "noun",
    "noun_restricted",
    "station",
    "pair",
    "pair_plus_after",
    "stem",
    "irregular",
}
PANELS = {
    "added": {"added"},
    "unlisted": {"unlisted"},
    "base": {"unlisted", "recorded"},
    "exposed": {"exposed"},
    "strict": {"unlisted"},
    "strict_unique": {"unlisted"},
    "added_unique": {"added"},
}


def sign_tail(w, losses):
    n = w + losses
    if not n:
        return 1.0
    step = comb(n, w)
    num = step
    for i in range(w, n):
        step = step * (n - i) // (i + 1)
        num += step
    return num / (1 << n)


def association(rows):
    # One-sided test of high agreement conditional on the two margins.
    n = len(rows)
    a = sum(x["sign"] == "+" for x in rows)
    b = sum(x["observed"] == "+" for x in rows)
    hit = sum(x["sign"] == x["observed"] == "+" for x in rows)
    if not n:
        return {}
    tail = sum(
        comb(a, i) * comb(n - a, b - i) for i in range(hit, min(a, b) + 1)
    ) / comb(n, b)
    return dict(
        actual_plus=b,
        actual_minus=n - b,
        pred_plus=a,
        pred_minus=n - a,
        plus_correct=hit,
        minus_correct=n - a - b + hit,
        expected=(a * b + (n - a) * (n - b)) / n,
        tail=tail,
    )


def outcome(r):
    t = r["test"]
    y = r["actual"]
    if t in {"pair", "pair_plus_after", "paired_stem", "wider_sun", "horizon"}:
        x, z = y.split()
        if t in {"wider_sun", "horizon"} and (
            x not in BOTH or z not in BOTH[x] or z == x
        ):
            return "other"
        if x == z:
            return "same"
        return "+" if r["delta"] == 400 else ("-" if r["delta"] == -400 else "other")
    if t == "pronoun":
        return {"انت": "+", "هو": "-"}.get(y, "other")
    if t in {"stem", "irregular"}:
        return "-" if y == r["provided"] else "+"
    if t == "whole":
        return {400: "+", -400: "-"}.get(r["delta"], "other")
    return {"تبيان": "+", "التبيان": "+", "بيان": "-", "البيان": "-"}.get(y, "other")


def panel(rows, name, first=True):
    keep = []
    seen = set()
    for r in rows:
        if r["group"] not in PANELS[name] or (first and not r["first"]):
            continue
        if (
            name in ("strict", "strict_unique", "added_unique")
            and r["copy_check"] != "clear"
        ):
            continue
        if name.endswith("unique") and r["masked"] in seen:
            continue
        keep.append(r)
        seen.add(r["masked"])
    return keep


def count(rows):
    if not rows:
        return {"n": 0}
    thing = rows[0]["test"]
    actual = Counter(r["observed"] for r in rows)
    win = sum(r["hit"] > r["baseline_hit"] for r in rows)
    loss = sum(r["hit"] < r["baseline_hit"] for r in rows)
    bysign = {}
    for s in ("+", "-"):
        items = [r for r in rows if r["sign"] == s]
        bysign[s] = {
            "n": len(items),
            "right": sum(r["hit"] for r in items),
            "base": sum(r["baseline_hit"] for r in items),
            "actual": dict(Counter(r["observed"] for r in items)),
        }
    out = dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        contexts=len({r["masked"] for r in rows}),
        correct=sum(r["hit"] for r in rows),
        baseline=sum(r["baseline_hit"] for r in rows),
        wins=win,
        losses=loss,
        paired=sign_tail(win, loss),
        actual=dict(actual),
        sign=bysign,
    )
    if thing in BINARY:
        assert all(
            r["observed"] in "+-" and (r["observed"] == r["sign"]) == bool(r["hit"])
            for r in rows
        )
        out["conditional"] = association(rows)
    if thing == "whole":
        out["copy"] = sum(r["actual"] == r["provided"] for r in rows)
        out["total_only"] = sum(r["observed"] == r["sign"] for r in rows)
    if thing == "paired_stem":
        out["without_change"] = actual["same"]
    if thing in BINARY or thing in ("paired_stem", "pronoun"):
        options = ["+", "-"] + (["same"] if thing == "paired_stem" else [])
        rivals = {}
        for opt in options:
            w = sum(r["hit"] and r["observed"] != opt for r in rows)
            losses = sum(not r["hit"] and r["observed"] == opt for r in rows)
            rivals[opt] = dict(
                right=actual[opt], wins=w, losses=losses, tail=sign_tail(w, losses)
            )
        out["constant"] = rivals
    return out


def compare(rows):
    tables = {}
    for key in sorted({r["test"] for r in rows}):
        subset = [r for r in rows if r["test"] == key]
        tables[key] = {g: count(panel(subset, g)) for g in PANELS}
        for g in ("added", "base", "exposed"):
            tables[key][g + "_all"] = count(panel(subset, g, False))
        if key in ("noun", "stem", "pair", "pair_plus_after"):
            for setting in (
                ("near_pair", "alone")
                if key == "noun"
                else (("close", "") if key == "stem" else ("sun", "other"))
            ):
                for name in ("added", "base", "strict"):
                    trial = [r for r in panel(subset, name) if r["detail"] == setting]
                    tables[key][name + "_" + (setting or "other")] = count(trial)
        if key in ("whole", "paired_stem"):
            for sign in ("+", "-"):
                for name in ("added", "base", "strict"):
                    group = [r for r in panel(subset, name, False) if r["sign"] == sign]
                    seen = {}
                    for r in group:
                        seen.setdefault(r["id"], r)
                    tables[key][name + "_" + sign] = count(list(seen.values()))
    return tables


def run(a):
    predictions = read(HERE / "predictions.csv")
    rows, scope = build(a.base, a.update, a.volumes, True)
    assert len(rows) == len(predictions)
    out = []
    for known, r in zip(predictions, rows, strict=True):
        assert all(str(r[x]) == v for x, v in known.items()), (
            known["id"],
            known["test"],
        )
        r["observed"] = outcome(r)
        out.append(
            {
                x: r[x]
                for x in [
                    "test",
                    "id",
                    "start",
                    "actual",
                    "delta",
                    "hit",
                    "baseline_hit",
                    "observed",
                ]
            }
        )
    counts = compare(rows)
    write(a.out / "answers.csv", out)
    save(a.out / "scores.json", counts)
    for test, gs in counts.items():
        print(test, end=" ")
        for name in ("added", "base", "strict", "strict_unique", "exposed"):
            c = gs[name]
            print(
                f"{name} {c.get('correct', 0)}:{c.get('baseline', 0)}/{c['n']}",
                end="  ",
            )
        print()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    run(args())
