"""Compare pre-recorded forecasts. The exact comparison in matched nouns is descriptive."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import comb, prod
from pathlib import Path
import argparse
import random

from corpus import HERE, read, save
from measure import A, number
from parallel import insertion
from rain import FORMS
from score import sign_tail


def ledger(folder, kind):
    g = read(folder / (kind + "-guesses.csv"))
    a = read(folder / (kind + "-answers.csv"))
    rows = []
    for p, t in zip(g, a, strict=True):
        for k in ("id", "test", "start"):
            assert p[k] == t[k]
        if kind == "rain":
            p["baseline"] = p["usual"]
            t["base"] = t["usual"]
        obs = t["delta"] if p["test"] == "number" else t["actual"]
        assert int(t["right"]) == (p["forecast"] == obs and bool(p["forecast"]))
        assert int(t["base"]) == (p["baseline"] == obs)
        rows.append(p | t)
    return rows


def results(rows):
    if not rows:
        return dict(n=0)
    hits = sum(int(r["right"]) for r in rows)
    baseline = sum(int(r["base"]) for r in rows)
    win = sum(r["right"] > r["base"] for r in rows)
    lose = sum(r["right"] < r["base"] for r in rows)
    ans = dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        hit=hits,
        hit_works=len({r["id"] for r in rows if int(r["right"])}),
        hit_contexts=len({r["masked"] for r in rows if int(r["right"])}),
        base=baseline,
        wins=win,
        losses=lose,
        tail=sign_tail(win, lose),
    )
    if "bab" in rows[0]:
        ans["bab"] = sum(
            int(r["bab"]) if "fmt" in r else int(r["bab"] == r["actual"]) for r in rows
        )
    return ans


def tasks(rows, all_tests):
    d = defaultdict(list)
    for r in rows:
        d[r["test"]].append(r)
    return {t: results(d[t]) for t in sorted(all_tests)}


def firsts(rows):
    return [r for r in rows if r["first"] == "1"]


def per(rows, key):
    vals = {}
    for r in rows:
        vals.setdefault(key(r), r)
    return list(vals.values())


def count(values):
    return dict(Counter(values))


def hyper(n, k, draw):
    """Exact distribution of successes when choosing draw of n positions, k marked."""
    return {
        i: Fraction(comb(k, i) * comb(n - k, draw - i), comb(n, draw))
        for i in range(max(0, k + draw - n), min(k, draw) + 1)
    }


def enrichment(rows):
    a = [r for r in rows if r["tag"] == "19"]
    h = sum(int(r["right"]) for r in a)
    v = hyper(len(rows), sum(int(r["right"]) for r in rows), len(a))
    return dict(
        congruent=results(a),
        others=results([r for r in rows if r["tag"] != "19"]),
        tail=float(sum(x for j, x in v.items() if j >= h)),
    )


def calls(rows):
    tests = set(r["test"] for r in rows)
    ev = [r for r in rows if r["part"] == "evaluate"]
    out = {}
    for label, sub in (
        [("all", ev), ("calibrate", [r for r in rows if r["part"] == "calibrate"])]
        + [(g, [r for r in ev if r["panel"] == g]) for g in ("base", "solar", "added")]
        + [("unlisted", [r for r in ev if r["group"] == "unlisted"])]
    ):
        for name, m in [
            ("", sub),
            (".prior", [r for r in sub if r["prior"] == "1"]),
            (".clear", [r for r in sub if r["prior"] == "0"]),
        ]:
            tri = [r for r in m if r["test"] == "trio"]
            tr = firsts(tri)
            other = [r for r in tri if r["root"] != "سمع"]
            z = dict(
                first=tasks(firsts(m), tests),
                all=tasks(m, tests),
                immediate=count(
                    r["actual"]
                    for r in firsts(m)
                    if r["test"] == "immediate" and r["actual"] in ("سمعت", "سمع")
                ),
                echo_control={
                    t: results(
                        firsts(
                            [r for r in m if r["test"] == "phrase" and r["tag"] == t]
                        )
                    )
                    for t in ("after", "without")
                },
                trio_patterns=count(r["pattern"] for r in tr),
                heard=results(
                    per([r for r in tri if r["root"] == "سمع"], lambda r: r["id"])
                ),
                nonhearing_per_work=enrichment([r for r in tr if r["root"] != "سمع"]),
                nonhearing_per_stem=enrichment(per(other, lambda r: r["root"])),
                nonhearing_per_work_and_stem=enrichment(
                    per(other, lambda r: (r["id"], r["root"]))
                ),
            )
            out[label + name] = z
    return out


def rates(rows):
    tally = Counter()
    for r in rows:
        if not r["delta"]:
            tally["unpriced"] += 1
            continue
        d = int(r["delta"]) * (1 if r["sign"] == "+" else -1)
        tally[d] += 1
        if r["inserted"] == "0":
            tally["residual." + str(d)] += 1
    table = {
        str(v): [tally[v], tally["residual." + str(v)]]
        for v in (0, -400, 300, 360, 380, 390, 399, 400, 401, 410, 420, 440, 500)
    }
    return dict(
        signed_all_and_residual=table,
        unpriced=tally["unpriced"],
        n=len(rows),
        signs=count(r["sign"] for r in rows),
    )


def permute(rows, draws=9999):
    rng = random.Random(40019)
    cells = defaultdict(list)
    for r in rows:
        a, b = r["actual"].split()
        assert a == r["given"]
        cells[r["frame"], r["sign"]].append((a, b))

    def hit(a, b, sign):
        return number(a, b) == (400 if sign == "+" else -400) and not (
            insertion(a, b) or insertion(b, a)
        )

    groups = []
    fixed = free = observed = 0
    for (frame, sign), members in sorted(cells.items()):
        b = [x[1] for x in members]
        observed += sum(hit(x, y, sign) for x, y in members)
        if len(set(b)) < 2:
            fixed += sum(hit(x, y, sign) for x, y in members)
            continue
        free += len(b)
        ok = [{y for y in set(b) if hit(x, y, sign)} for x, _ in members]
        groups.append((ok, b))
    h = Counter()
    for _ in range(draws if groups else 1):
        v = fixed
        for ok, b in groups:
            rng.shuffle(b)
            v += sum(y in expected for y, expected in zip(b, ok, strict=True))
        h[v] += 1
    return dict(
        eligible=len(rows),
        exchangeable=free,
        groups=len(groups),
        observed=observed,
        distribution=h,
        tail=(sum(m for x, m in h.items() if x >= observed) + 1)
        / (sum(h.values()) + 1),
    )


def comparisons(rows):
    out = {}
    for group, parts in [
        ("base", ["unlisted", "recorded"]),
        ("added", ["added"]),
        ("exposed", ["exposed"]),
        ("unlisted", ["unlisted"]),
    ]:
        gs = [r for r in rows if r["group"] in parts]
        for prefix, g in [(".all", gs), ("", firsts(gs))]:
            marks = [r for r in g if r["test"] == "number"]
            title = [r for r in g if r["test"] == "title"]
            ties = [r for r in g if r["test"] == "coordination"]
            obj = dict(
                summary=tasks(g, {r["test"] for r in rows}),
                number=rates(marks),
                no_prior_pair=rates([r for r in marks if r["paired"] == "0"]),
                title_patterns=count(r["actual"] for r in title),
                title_by_sign={
                    k: results([r for r in title if r["sign"] == k]) for k in ("+", "-")
                },
                distinct=results(
                    [r for r in title if len(set(r["actual"].split())) == 2]
                ),
                horizon=results([r for r in title if r["frame"] == "افق"]),
                coordination_bayan=sum(r["actual"] == A for r in ties),
                mention=results([r for r in ties if r["frame"] == "الذكر و"]),
            )
            if not prefix:
                obj["permute"] = permute(marks)
            out[group + prefix] = obj
    return out


def five(rows, obs):
    out = {}
    for panel in ("BH", "BB", "example"):
        g = [r for r in rows if r["panel"] == panel]
        notes = [r for r in obs if r["panel"] == panel]
        w = [r for r in notes if r["kind"] == "window"]
        tests = {r["test"] for r in rows}
        obj = dict(
            first=tasks(firsts(g), tests),
            all=tasks(g, tests),
            no_overlap=tasks([r for r in firsts(g) if not int(r["prior"])], tests),
        )
        windows = {}
        for name in (
            "any",
            "near",
            "whole",
            "article",
            "near whole",
            "near article",
            "near whole article",
        ):
            chk = [
                r
                for r in w
                if name == "any" or set(name.split()) <= set(r["flags"].split())
            ]
            windows[name] = dict(
                n=len(chk),
                works=len({r["id"] for r in chk}),
                mirror=sum(r["result"] == "ABCBA" for r in chk),
                repeat=sum(r["result"] == "ABCAB" for r in chk),
                exact=sum("exact" in r["flags"] for r in chk),
            )
        obj["windows"] = windows
        obj["six"] = {}
        for tag in ("all", "first"):
            z = [
                r
                for r in notes
                if r["kind"] == "six" and (tag == "all" or r["tag"] == tag)
            ]
            obj["six"][tag] = dict(
                n=len(z),
                equal_last_three=sum(len(set(r["cue"].split()[-3:])) == 1 for r in z),
                mirror=sum(r["result"] == "ABCBA" for r in z),
            )
        d = [r for r in notes if r["kind"] == "distance"]
        obj["distance"] = {
            k: count(int(r["gap"]) for r in d if k == "all" or r["tag"] == k)
            for k in ("+", "-", "same", "all")
        }
        obj["tibyan"] = count(
            r["tag"] or "other" for r in notes if r["kind"] == "tibyan"
        )
        out[panel] = obj
    return out


def exact_pair(rows):
    """Distinct directions are in disjoint strata in this ledger. No fit parameters."""
    sets = defaultdict(list)
    for r in rows:
        sets[r["noun2"]].append(r)
    parts = []
    used = set()
    for x, y in (("ماج", "هطلت"), ("هطلت", "ماج")):
        for k, v in sorted(sets.items()):
            i = sum(r["a"] == x for r in v)
            j = sum(r["b"] == y for r in v)
            if not i * j:
                continue
            assert k not in used
            used.add(k)
            parts.append(
                dict(
                    noun=k,
                    n=len(v),
                    slots=i,
                    available=j,
                    first=x,
                    second=y,
                    actual=sum(r["a"] == x and r["b"] == y for r in v),
                )
            )
    h = Counter()
    for group in product(
        *(hyper(p["n"], p["available"], p["slots"]).items() for p in parts)
    ):
        h[sum(x for x, u in group)] += prod(u for x, u in group)
    assert sum(h.values()) == 1
    observed = sum(p["actual"] for p in parts)
    prob = sum(x for n, x in h.items() if n >= observed)
    return dict(
        strata=parts,
        observed=observed,
        tail=str(prob),
        decimal=float(prob),
        distribution={k: str(x) for k, x in h.items()},
    )


def rain(rows, spans, example):
    out = dict(conditional=exact_pair(example), counts={})
    for panel in sorted({r["panel"] for r in rows}):
        part = [r for r in rows if r["panel"] == panel]
        single = [r for r in part if r["test"] == "single"]
        form = {}
        for noun in (
            "بحر",
            "امطار",
            "مطر",
            "بحار",
            "البحر",
            "الامطار",
            "المطر",
            "البحار",
        ):
            z = [r for r in single if r["noun"] == noun]
            form[noun] = dict(
                all=results(z),
                restricted=results([r for r in z if r["actual"] in FORMS]),
            )
        obj = dict(before=form)
        z = [r for r in spans if r["panel"] == panel and int(r["plain"])]
        obj["spacings"] = count(r["a"] + " " + r["b"] + " " + r["gap"] for r in z)
        for fmt in (
            "separate",
            "prefix_separate",
            "joined",
            "prefix_joined",
            "expanded",
        ):
            g = [
                r
                for r in part
                if r["test"] != "single" and (fmt == "expanded" or r["fmt"] == fmt)
            ]
            data = {}
            for t in ("ahead", "verb", "fragrance", "both", "back", "short"):
                cells = [r for r in g if r["test"] == t]
                if not cells:
                    continue
                dirs = {}
                for sign in ("+", "-", "any"):
                    sub = [r for r in cells if sign == "any" or r["sign"] == sign]
                    one = per(sub, lambda r: r["id"])
                    dirs[sign] = dict(all=results(sub), first=results(one))
                    if t in ("ahead", "verb", "fragrance"):
                        dirs[sign]["care"] = results(
                            [r for r in sub if r["other"] == "عنايتي"]
                        )
                    if t in ("both", "short"):
                        dirs[sign]["correct_value"] = sum(
                            r["delta"] == ("400" if r["sign"] == "+" else "-400")
                            for r in sub
                        )
                data[t] = dirs
            if data:
                obj[fmt] = data
        out["counts"][panel] = obj
    return out


def main(folder):
    summary = {
        "call": calls(ledger(folder, "call")),
        "parallel": comparisons(ledger(folder, "parallel")),
        "five": five(ledger(folder, "five"), read(folder / "five-structure.csv")),
        "rain": rain(
            ledger(folder, "rain"),
            read(folder / "rain-spans.csv"),
            read(folder / "nature.csv"),
        ),
    }
    save(folder / "followup.json", summary)
    print("Exact conditional comparison", summary["rain"]["conditional"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
