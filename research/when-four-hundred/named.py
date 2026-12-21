"""Letter names in a paired frame. Separate the original paragraph and other early examples."""

from collections import Counter, defaultdict
from pathlib import Path
import argparse
import re

from corpus import HERE, position, save, write
from hearing import mode
from measure import number, signature, VALUES
from rain import panels
from score import sign_tail
from witness import read_pair, change
from four_places import value, save_zip, saved_zip
from predict import GLYPHS, LETTER_NAMES

TABLE = {t: c for t, c in zip(LETTER_NAMES, GLYPHS.replace("ز", "زز"), strict=True)}
assert len(set(TABLE.values())) == 28 and set(GLYPHS) == set(VALUES)
FULL = {p + t: c for t, c in TABLE.items() for p in ("", "ال")}
EXT = {p + t[:-1]: c for t, c in TABLE.items() if t.endswith("اء") for p in ("", "ال")}
KNOWN = {
    "BB00047",
    "BB00012",
    "BB00226",
    "BB00045",
    "BB00046",
    "BH08342",
    "BH07940",
    "BH01013",
    "BH02259",
}
KNOWN.update({"BH04856", "BH09187", "BH10312", "BH08352", "BH01847", "BH04053"})
FORMULAS = [
    "ماكانومايكون",
    "ماقالومايقول",
    "شهدالقمروشهدتالشمس",
    "اعترفالنجمواعترفتالسماء",
    "اقراللسانواقرتالاشياء",
    "انتاللهوانالتاء",
    "طلعقمرالنبوة",
    "طلعتالشمس",
    "طلعتشمس",
]
FORM_RE = re.compile(r"(?<!\S)ما (?:كان و ?ما يكون|قال و ?ما يقول)(?!\S)")


def all_events(w):
    for j, t in enumerate(w):
        if j < 2 or not t.startswith("و"):
            continue
        h = j + (3 if t == "و" else 2)
        if h > len(w):
            continue
        result = read_pair(w, h)
        if result and result[0] == j - 2:
            yield h, result


def guesses(n, k, g, info, h, r, w, detail):
    i, fmt, a, b, z, u, x, y = r
    for pos, name in (("N", z), ("M", u)):
        letter = FULL.get(name) or EXT.get(name)
        if not letter:
            continue
        code = "full" if name in FULL else "short"
        ctx = signature(" ".join(w[max(0, i - 3) : h - 2] + ["_"] + w[h - 1 : h + 3]))
        for rule, base in (("detach", x), ("literal", a)):
            for sign in ("-", "+"):
                if sign == "-" and not (len(base) > 1 and base.endswith(letter)):
                    continue
                forecast = base[:-1] if sign == "-" else base + letter
                key = (pos, name)
                q = dict(
                    panel=info,
                    group=g,
                    id=k,
                    early=int(k in KNOWN),
                    start=position(n, i),
                    target=position(n, h - 2),
                    fmt=fmt,
                    slot=pos,
                    name=name,
                    letter=letter,
                    kind=code,
                    form=rule,
                    sign=sign,
                    given=base,
                    forecast=forecast,
                    masked=ctx,
                    ordinary="",
                )
                detail.append((q, key, y))


def capture(a):
    totals = defaultdict(Counter)
    captured = []
    cases = []
    controls = defaultdict(Counter)
    shifts = defaultdict(Counter)
    train = defaultdict(Counter)
    mentions = []
    seen = set()
    for g, k, ps, lang in panels(a):
        tag = "BH" if k.startswith("BH") else g
        summary = totals[tag]
        summary["works"] += 1
        for n, w in ps.items():
            summary["tokens"] += len(w)
            if not w:
                continue
            raw = "".join(w)
            for expr in FORMULAS:
                if expr in raw:
                    summary["tight." + expr] += raw.count(expr)
                    mentions.append(
                        dict(
                            panel=tag,
                            id=k,
                            paragraph=n,
                            phrase=expr,
                            kind="continuous",
                            n=raw.count(expr),
                        )
                    )
            if "ما" in w and ("كان" in w or "قال" in w):
                for expr, count in Counter(
                    m[0] for m in FORM_RE.finditer(" ".join(w))
                ).items():
                    summary["words." + expr.replace(" ", "")] += count
                    mentions.append(
                        dict(
                            panel=tag,
                            id=k,
                            paragraph=n,
                            phrase=expr,
                            kind="words",
                            n=count,
                        )
                    )
            if len(w) < 4:
                continue
            for h, pieces in all_events(w):
                i, fmt, a0, b, z, u, x, y = pieces
                both = z.startswith("ال") and u.startswith("ال")
                d = change(x, y)
                dl = change(a0, y)
                dx = value(x)
                dy = value(y)
                step = dy - dx if None not in (dy, dx) else ""
                names = z in FULL or u in FULL or z in EXT or u in EXT
                if names:
                    guesses(n, k, g, tag, h, pieces, w, cases)
                    if tag == "BB" and k != "BB00047":
                        for r, name in (("N", z), ("M", u)):
                            if name in FULL or name in EXT:
                                train[r, name][y] += 1
                for scope in ("any", "article") if both else ("any",):
                    summary[scope] += 1
                    if d != "other":
                        summary[scope + "." + d] += 1
                    if dl != "other":
                        summary[scope + ".literal." + dl] += 1
                    if step in (-400, 400):
                        summary[scope + "." + str(step)] += 1
                    if d in ("+", "-"):
                        if z == "الله" or u == "الله":
                            summary[scope + ".God." + d] += 1
                        if u in FULL:
                            summary[scope + ".M_name." + d] += 1
                        if z in FULL:
                            summary[scope + ".N_name." + d] += 1
                        if x in ("ان", "انت"):
                            summary[scope + ".anta." + d] += 1
                        if u in ("التاء", "تاء"):
                            summary[scope + ".M_ta." + d] += 1
                        if d != dl:
                            summary[scope + ".changed." + d] += 1
                    if len(x) > 1 and x.endswith("ت") and z == "الله" and fmt == "join":
                        for suffix in ("any", "Y_an") if y == "ان" else ("any",):
                            c = controls[tag + "." + scope + "." + suffix]
                            c["n"] += 1
                            c["exact"] += int(u == "التاء")
                            c["ta"] += int(FULL.get(u) == "ت")
                            c["other_work"] += int(k != "BB00047")
                            c["other_ta"] += int(k != "BB00047" and FULL.get(u) == "ت")
                    if tag in ("BB", "BH"):
                        for first, second, sign in ((x, y, "+"), (y, x, "-")):
                            if (
                                len(first) + 1 == len(second)
                                and second.startswith(first)
                                and second[-1] in VALUES
                            ):
                                shifts[tag + "." + scope + "." + sign][second[-1]] += 1
                if tag in ("BB", "BH") and (
                    d in ("+", "-") or dl in ("+", "-") or step in (-400, 400)
                ):
                    captured.append(
                        dict(
                            panel=tag,
                            id=k,
                            at=position(n, i),
                            fmt=fmt,
                            article=int(both),
                            a=a0,
                            n=z,
                            b=b,
                            m=u,
                            first=x,
                            second=y,
                            sign=d,
                            literal=dl,
                            delta=step,
                            written=number(a0, b),
                        )
                    )
    freq = {k: mode(v) for k, v in train.items()}
    predictions = []
    answers = []
    for row, key, y in cases:
        row["ordinary"] = freq.get(key, "—")
        mark = tuple(row[k] for k in ("panel", "id", "slot", "form", "kind", "sign"))
        row["first"] = int(mark not in seen)
        seen.add(mark)
        predictions.append(row)
        answers.append(
            {k: row[k] for k in ("id", "slot", "target", "form", "sign")}
            | dict(
                answer=y,
                right=int(row["forecast"] == y),
                copy=int(row["given"] == y),
                base=int(row["ordinary"] == y),
                delta=number(row["given"], y),
            )
        )
    data = dict(
        totals=totals,
        controls=controls,
        shifts=shifts,
        bab={" ".join(k): v for k, v in freq.items()},
    )
    return predictions, answers, captured, mentions, data


def score(rows):
    tally = Counter()
    for r in rows:
        for key in ("right", "base", "copy"):
            tally[key] += r[key]
    tally["n"] = len(rows)
    tally["works"] = len(set(r["id"] for r in rows))
    tally["letters"] = len(set(r["letter"] for r in rows if r["right"]))
    tally["contexts"] = len(set(r["masked"] for r in rows if r["right"]))
    out = dict(tally)
    for key in ("base", "copy"):
        win = sum(r["right"] > r[key] for r in rows)
        loss = sum(r["right"] < r[key] for r in rows)
        out[key + "_tail"] = sign_tail(win, loss)
    return out


def main(a):
    g, t, ev, m, summary = capture(a)
    if not a.reveal:
        save_zip(a.out / "named-guesses.csv.gz", g)
        print("Saved", len(g), "forecasts", flush=True)
        return
    assert all(
        {k: str(v) for k, v in x.items()} == y
        for x, y in zip(g, saved_zip(HERE / "named-guesses.csv.gz"), strict=True)
    )
    results = {}
    cells = defaultdict(list)
    for x, y in zip(g, t, strict=True):
        z = x | y
        key = ".".join(
            str(x[s]) for s in ("panel", "early", "slot", "form", "kind", "sign")
        )
        cells[key].append(z)
    for k, v in cells.items():
        results[k] = dict(all=score(v), first=score([r for r in v if r["first"]]))
    summary["scores"] = results
    save_zip(a.out / "named-answers.csv.gz", t)
    write(a.out / "named-sites.csv", ev)
    write(a.out / "named-echoes.csv", m)
    save(a.out / "named.json", summary)
    print("Verified", len(g), "forecasts")


def arguments():
    p = argparse.ArgumentParser()
    for s in ("base", "update", "volumes", "school", "history", "typed"):
        p.add_argument(s, type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    p.add_argument("--reveal", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Do not skip assertions.")
    main(arguments())
