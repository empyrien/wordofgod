"""Can the four positions distinguish two traditional lists? Keep every miss and abstention."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from realms import AUTHORS, REALMS, c, words, compare

RUBY = words(["ياقوت"])
POWER = words(["قوة"])
ORDERS = {"M": " ".join(REALMS[2::-1] + REALMS[3:]), "L": " ".join(REALMS)}


def forecast(a, b, d, e):
    g = b - a
    errors = {k: abs(d - b - g) + abs(e - d - n * g) for k, n in (("M", 2), ("L", 1))}
    exact = next((k for k, v in errors.items() if v == 0), "-")
    close = " ".join(k for k, v in errors.items() if v == 1)
    return exact, close, d + g


def data(collection, windows):
    needed = defaultdict(list)
    for r in windows:
        if int(r["discovery"]):
            continue
        needed[r["pin"]].append(r)
    results = []
    source = {}
    for pin, _, raw in c.inv.records(collection):
        if pin not in needed:
            continue
        ps = c.inv.paragraphs(raw)
        for r in needed[pin]:
            p = int(r["paragraph"])
            w = c.inv.normalize(ps[p - 1]).split()
            a, b, d, e = map(int, r["positions"].split())
            prediction, close, x = forecast(a, b, d, e)
            assert (a, e) == (int(r["start"]), int(r["end"]))
            span = tuple(w[a - 1 : e])
            if int(r["primary"]):
                source[pin] = span
            actual = next((k for k, v in ORDERS.items() if r["order"] == v), "other")
            marks = [i for i in range(a + 1, e) if i not in (b, d) and w[i - 1] in RUBY]
            lexical = "M" if marks else "L"
            extra = prediction == "M" or ("M" in close and x < e)
            rowslot = w[x - 1] if extra else ""
            fore = w[x - 2] if extra else ""
            results.append(
                dict(
                    pin=pin,
                    paragraph=p,
                    start=a,
                    main=int(r["main"]),
                    primary=int(r["primary"]),
                    gaps=f"{b - a} {d - b} {e - d}",
                    spacing=prediction,
                    error_one=close,
                    actual=actual,
                    spacing_right=int(prediction == actual),
                    inner_position=x if extra else "",
                    inner_word=rowslot,
                    before=fore,
                    ruby=int(rowslot in RUBY) if extra else "",
                    power=int(fore in POWER) if extra else "",
                    ruby_positions=" ".join(map(str, marks)),
                    lexical=lexical,
                    lexical_right=int(lexical == actual),
                )
            )
    return sorted(results, key=lambda r: (r["pin"], r["paragraph"], r["start"])), source


def clusters(spans, length):
    parents = {k: k for k in spans}

    def root(i):
        while parents[i] != i:
            i = parents[i]
        return i

    seen = {}
    for pin in sorted(spans):
        w = spans[pin]
        substrings = (
            [w]
            if length == 0
            else [w[i : i + length] for i in range(len(w) - length + 1)]
        )
        for s in substrings:
            previous = seen.setdefault((pin[:2], s), pin)
            a, b = sorted((root(previous), root(pin)))
            parents[b] = a
    return {k: root(k) for k in spans}


def scores(rows):
    called = [r for r in rows if r["spacing"] != "-"]
    out = dict(
        windows=len(rows),
        actual=Counter(r["actual"] for r in rows),
        ruby_present=sum(r["lexical"] == "M" for r in rows),
        lexical_all=sum(r["lexical_right"] for r in rows),
        called=len(called),
        spacing_right=sum(r["spacing_right"] for r in called),
        fixed_M=sum(r["actual"] == "M" for r in called),
        fixed_L=sum(r["actual"] == "L" for r in called),
        lexical_called=sum(r["lexical_right"] for r in called),
        one_away=sum(r["spacing"] == "-" and bool(r["error_one"]) for r in rows),
        wins=sum(r["spacing_right"] > r["lexical_right"] for r in called),
        losses=sum(r["spacing_right"] < r["lexical_right"] for r in called),
    )
    for rule in ("M", "L"):
        calls = [r for r in called if r["spacing"] == rule]
        out[rule] = dict(
            n=len(calls),
            correct=sum(r["spacing_right"] for r in calls),
            no_ruby=sum(r["lexical"] == "L" for r in calls),
            no_ruby_right=sum(
                r["lexical"] == "L" and r["spacing_right"] for r in calls
            ),
        )
        if rule == "M":
            out[rule].update(
                inner_ruby=sum(r["ruby"] for r in calls),
                power=sum(r["power"] for r in calls),
                both=sum(r["ruby"] and r["power"] for r in calls),
            )
    return out


def main(collection, out):
    windows = c.read(out / "windows.csv")
    allrows, spans = data(collection, windows)
    primary = [r for r in allrows if r["primary"]]
    assert len(primary) == len(spans) == 79
    chosen = {"primary": primary}
    for n, label in [(0, "exact"), (7, "seven")]:
        group = clusters(spans, n)
        chosen[label] = [r for r in primary if r["pin"] == group[r["pin"]]]
        for r in allrows:
            r[label + "_root"] = group[r["pin"]] if r["primary"] else ""
    chosen["later"] = [r for r in allrows if r["main"] and not r["primary"]]
    outcomes = {
        s: {a: scores([r for r in rows if r["pin"].startswith(a)]) for a in AUTHORS}
        for s, rows in chosen.items()
    }
    # Raw-window probabilities are a deliberate illustration of a wrong independence assumption.
    pooled = [r for r in windows if r["main"] == "1" and r["discovery"] == "0"]
    for r in pooled:
        r["predicted_order"] = int(r["predicted_order"])
    outcomes["diagnostic"] = {
        s: compare(g)
        for s, g in {
            "pooled": pooled,
            "pooled_without_book": [r for r in pooled if r["pin"] != "BB00003"],
            "primary_without_book": [
                r for r in pooled if r["pin"] != "BB00003" and r["primary"] == "1"
            ],
        }.items()
    }
    c.write(out / "spacing.csv", allrows)
    c.save(out / "spacing.json", outcomes)
    for s in ("primary", "seven", "later"):
        for a in AUTHORS:
            v = outcomes[s][a]
            print(
                s,
                a,
                v["windows"],
                v["called"],
                v["spacing_right"],
                v["lexical_called"],
                v["M"],
                v["L"],
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
