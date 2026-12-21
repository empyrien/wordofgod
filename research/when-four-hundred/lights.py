"""The Báb's two settings for the rising sun. The forecast always precedes its score."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import pairwise
import argparse
import csv
import gzip

from corpus import HERE, corpora, read, position, write, save, inv
from freeze import duplicates, windows
from hearing import verify, mode
from measure import number, signature
from parallel import insertion
from score import sign_tail

SUN, MOON = "شمس", "قمر"
FEM = set(
    inv.normalize(
        "شمس سماء نفس راية نسمة كلمة شجرة ورقة نار نجمة آية سحابة زهرة"
    ).split()
)
MASC = set("قمر كوكب بدر نجم نور فجر سراج نير".split())
CELESTIAL = {SUN, MOON}
NAMES = {p + t: t for t in FEM | MASC for p in ("", "ال")}
STA = {p + t for t in ("كوكب", "نجم") for p in ("", "ال")}
VERBS = {s + t: s for s in ("طلع", "اشرق", "غرب") for t in ("", "ت")}
TIMING = set("اذا اذ حين لما فلما ما كلما قد كما".split())


def prior():
    touched = set()
    for name in (
        "predictions",
        "call-guesses",
        "five-guesses",
        "parallel-guesses",
        "rain-guesses",
    ):
        for r in read(HERE / (name + ".csv")):
            for field in ("start", "source", "cue"):
                for loc in r.get(field, "").split():
                    if "." in loc and loc.split(".")[0].isdigit():
                        touched.add((r["id"], int(loc.split(".")[0])))
    with gzip.open(HERE / "ranks-guesses.csv.gz", "rt", encoding="utf8") as f:
        for r in csv.DictReader(f):
            touched.add((r["id"], int(r["start"].split(".")[0])))
    for r in read(HERE / "variants.csv"):
        if r["change"] != "same":
            touched.add((r["id"], int(r["pi_position"].split(".")[0])))
    for name, fields in [
        ("five-structure", ["start", "end"]),
        ("nature", ["start"]),
        ("equal-bases", ["start"]),
        ("rain-spans", ["start", "end"]),
    ]:
        for r in read(HERE / (name + ".csv")):
            for field in fields:
                touched.add((r["id"], int(r[field].split(".")[0])))
    return touched


def form(x, relax):
    if x in VERBS:
        return x
    if relax and x[:1] in ("ف", "و") and x[1:] in VERBS:
        return x[1:]
    return ""


def ordinal(t):
    return 1 if NAMES[t] in FEM else 0


def roles(words):
    groups = [j for j, x in enumerate(words) if x in NAMES]
    sun = [i for i in groups if NAMES[words[i]] in CELESTIAL]
    for i in groups:
        if i:
            yield ("single" if i in sun else "control"), (i,)
    for base, seq in (("pair", sun), ("field", groups)):
        for i, j in pairwise(seq):
            if (
                i
                and 1 < j - i <= 40
                and (base == "pair" or ordinal(words[i]) != ordinal(words[j]))
            ):
                repeat = NAMES[words[i]] == NAMES[words[j]]
                yield ("repeat" if repeat else base), (i, j)


def reveal(rows, answer):
    names = rows["nouns"].split()
    xs = answer.split()
    assert len(names) == len(xs)
    pair = len(xs) == 2
    d = number(*xs) if pair else ""
    add = int(pair and (insertion(*xs) or insertion(*reversed(xs))))
    sign = rows["sign"]
    hit = int(bool(sign) and d == (400 if sign == "+" else -400))
    info = {}
    for p in ("literal", "relaxed"):
        words = [form(x, p == "relaxed") for x in xs]
        stems = [VERBS.get(t, "") for t in words]
        if all(stems) and len(set(stems)) == 1:
            info[p] = stems[0]
            info[p + "_correct"] = int(
                " ".join(words) == " ".join(stems[0] + "ت" * ordinal(t) for t in names)
            )
            info[p + "_bare"] = int(all(t == stems[0] for t in words))
            info[p + "_long"] = int(all(t.endswith("ت") for t in words))
            info[p + "_sun"] = int(
                " ".join(words)
                == " ".join(stems[0] + "ت" * int(t == SUN) for t in names)
            )
        else:
            info.update({p + s: "" for s in ("", "_correct", "_bare", "_long", "_sun")})
    return {k: rows[k] for k in ("id", "category", "at")} | dict(
        actual=answer, delta=d, ta=add, signed=hit, other=int(hit and not add), **info
    )


def event(w, n, label, places, common):
    xs = [w[i] for i in places]
    targets = [i - 1 for i in places]
    a, b = places[0], places[-1]
    pair = len(xs) == 2
    sign = ("+" if ordinal(xs[-1]) else "-") if pair and label != "repeat" else ""
    short = [NAMES[t] for t in xs]
    joins = w[a + 1 : b - 1] if pair else []
    tail = ""
    for link in ("فلما افل", "و ما", "ثم"):
        if (
            joins
            and " ".join(joins).endswith(link)
            and (
                len(joins) == len(link.split()) or " ".join(joins).endswith(" " + link)
            )
        ):
            tail = link
            break

    def prefer(verb):
        return " ".join(verb + "ت" * ordinal(t) for t in xs)

    back = w[max(0, a - 40) : a - 1]
    mask = signature(
        " ".join(
            "_" if i in targets else w[i]
            for i in range(max(0, a - 6), min(len(w), b + 6))
        )
    )
    return dict(
        category=label,
        at=" ".join(position(n, i) for i in targets),
        nouns=" ".join(xs),
        types=" ".join(short),
        sign=sign,
        gap=b - a if pair else "",
        star=int(bool(set(back) & STA)),
        time=w[a - 2] if a >= 2 and w[a - 2] in TIMING else "",
        link=tail,
        forecast=prefer("طلع"),
        shine=prefer("اشرق"),
        two="طلعت انار" if short == [SUN, MOON] else "",
        baseline=" ".join(common.get(t, "—") for t in xs),
        masked=mask,
    ), targets


def build(a):
    visited = prior()
    freq = defaultdict(Counter)
    records = []
    modes = {}
    seen = set()
    checks = set()
    for g, k, ps, lang in corpora(a.base, a.update):
        if g == "BB":
            for w in ps.values():
                for i, t in enumerate(w):
                    if i and t in NAMES:
                        freq[t][w[i - 1]] += 1
            continue
        if not modes:
            modes = {t: mode(freq[t]) for t in sorted(NAMES)}
        for n, w in ps.items():
            if not NAMES.keys() & set(w):
                continue
            for label, places in roles(w):
                g0, targets = event(w, n, label, places, modes)
                windows_here = [windows(w, j) for j in targets]
                checks.update(t for t in windows_here if t)
                key = (k, label)
                guess = dict(
                    group=g,
                    id=k,
                    language=lang,
                    prior=int((k, n) in visited),
                    first=int(key not in seen),
                    **g0,
                )
                seen.add(key)
                records.append((guess, windows_here, " ".join(w[j] for j in targets)))
    dup = duplicates(checks, a.volumes)
    proposals = []
    outcomes = []
    for r, ws, actual in records:
        r["copy_check"] = (
            "BRL"
            if any(t in dup for t in ws)
            else ("short" if not all(ws) else "clear")
        )
        proposals.append(r)
        if a.reveal:
            outcomes.append(reveal(r, actual))
    return proposals, outcomes, modes


def order(r):
    return r["id"], tuple(map(int, r["at"].split()[0].split(".")))


def strict(r):
    return (
        r["group"] == "unlisted" and not int(r["prior"]) and r["copy_check"] == "clear"
    )


def leading(items):
    chosen = {}
    for r in sorted(items, key=order):
        chosen.setdefault(r["id"], r)
    return list(chosen.values())


def paired(forecast, base):
    wins = sum(x > y for x, y in zip(forecast, base, strict=True))
    losses = sum(x < y for x, y in zip(forecast, base, strict=True))
    return dict(base=sum(base), win=wins, loss=losses, tail=sign_tail(wins, losses))


def open_score(rows):
    n = len(rows)
    if not n:
        return {"n": 0}
    size = len(rows[0]["nouns"].split())
    predicted = [r["forecast"] == r["actual"] for r in rows]
    out = dict(
        n=n,
        works=len({r["id"] for r in rows}),
        correct=sum(predicted),
        contexts=len({r["masked"] for r, t in zip(rows, predicted) if t}),
    )
    for key in ("baseline", "shine", "bare", "long"):
        base = [
            r["actual"]
            == (
                " ".join([{"bare": "طلع", "long": "طلعت"}[key]] * size)
                if key in ("bare", "long")
                else r[key]
            )
            for r in rows
        ]
        out[key] = paired(predicted, base)
    if size == 2:
        out["sign"] = dict(
            exact=sum(r["signed"] for r in rows),
            residual=sum(r["other"] for r in rows),
            opposite=sum(
                str(r["delta"]) == ("-400" if r["sign"] == "+" else "400")
                for r in rows
                if r["sign"]
            ),
            same=sum(r["delta"] == 0 for r in rows),
            unpriced=sum(r["delta"] == "" for r in rows),
        )
        out["fixed_joins"] = dict(Counter(r["link"] for r in rows if r["link"]))
        out["earlier_star"] = sum(r["star"] for r in rows)
        up = [r for r in rows if r["two"]]
        out["two_verb"] = dict(
            n=len(up), correct=sum(r["actual"] == r["two"] for r in up)
        )
    return out


def supplied(rows, key):
    predicted = [r[key + "_correct"] for r in rows]
    out = dict(
        n=len(rows),
        right=sum(predicted),
        contexts=len({r["masked"] for r in rows if r[key + "_correct"]}),
    )
    if not rows:
        return out
    for s in ("long", "bare", "sun"):
        out[s] = paired(predicted, [r[key + "_" + s] for r in rows])
    out["delta"] = dict(Counter(str(r["delta"]) for r in rows if r["sign"]))
    return out


def summarize(ledger, common):
    results = {}
    for label, items in (
        ("added", [r for r in ledger if r["group"] == "added"]),
        ("base", [r for r in ledger if r["group"] in ("recorded", "unlisted")]),
        ("unlisted", [r for r in ledger if r["group"] == "unlisted"]),
        ("strict", [r for r in ledger if strict(r)]),
        ("exposed", [r for r in ledger if r["group"] == "exposed"]),
    ):
        groups = defaultdict(list)
        for r in items:
            k = r["category"]
            groups[k].append(r)
            if k == "single":
                groups[r["types"]].append(r)
                if r["time"]:
                    groups["clock"].append(r)
            if k in ("field", "pair"):
                groups[k + r["sign"]].append(r)
            if k == "field" and not set(r["types"].split()) & CELESTIAL:
                groups["other_field"].append(r)
        block = {}
        for k in (
            "single",
            "control",
            SUN,
            MOON,
            "clock",
            "pair",
            "pair+",
            "pair-",
            "repeat",
            "field",
            "field+",
            "field-",
            "other_field",
        ):
            g = groups[k]
            first = leading(g)
            entry = dict(first=open_score(first), all=open_score(g))
            if k != "repeat":
                for tag in ("literal", "relaxed"):
                    forms = [r for r in g if r[tag]]
                    one = leading(forms)
                    rises = [r for r in forms if r[tag] == "طلع"]
                    entry[tag] = dict(
                        first=supplied(one, tag),
                        all=supplied(forms, tag),
                        rise=supplied(leading(rises), tag),
                        all_rise=supplied(rises, tag),
                    )
            block[k] = entry
        by_noun = {}
        for name in sorted(NAMES):
            rr = [r for r in groups["single"] + groups["control"] if r["nouns"] == name]
            by_noun[name] = dict(
                n=len(rr),
                literal=dict(Counter(r["actual"] for r in rr if r["literal"])),
                relaxed=dict(Counter(r["actual"] for r in rr if r["relaxed"])),
            )
        block["nouns"] = by_noun
        results[label] = block
    return dict(bab=common, results=results)


def main(a):
    g, t, m = build(a)
    if a.reveal:
        verify(g, HERE / "lights-guesses.csv")
        write(a.out / "lights-answers.csv", t)
        save(
            a.out / "lights.json",
            summarize([p | x for p, x in zip(g, t, strict=True)], m),
        )
        return
    write(a.out / "lights-guesses.csv", g)
    for name, pool in [
        ("added", [r for r in g if r["group"] == "added"]),
        ("strict", [r for r in g if strict(r)]),
        ("base", [r for r in g if r["group"] in ("recorded", "unlisted")]),
    ]:
        for label in ("pair", "clock", "single"):
            rows = [
                r
                for r in pool
                if (
                    r["category"] == label
                    or (label == "clock" and r["category"] == "single" and r["time"])
                )
            ]
            print(
                name,
                label,
                len(rows),
                [
                    {
                        k: r[k]
                        for k in ("id", "at", "time", "nouns", "forecast", "copy_check")
                    }
                    for r in sorted(rows, key=order)[:1]
                ],
            )


def arguments():
    p = argparse.ArgumentParser()
    for k in ("base", "update", "volumes"):
        p.add_argument(k, type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    p.add_argument("--reveal", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required.")
    main(arguments())
