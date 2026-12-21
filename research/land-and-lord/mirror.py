"""Census of the two stem orders in short blocks and sensitivity to the written vocative."""

import json
import re
import sys
from collections import defaultdict, Counter
from itertools import product, pairwise
from pathlib import Path

from turns import (
    PAIR,
    MODES,
    HERE,
    c,
    documents,
    MARKS,
    normalized,
    forms,
    summary,
    location,
    idx,
    save,
)
from passages import value


def variants(x, mode):
    if mode == "strict":
        return [x]
    t = (
        {"", "ال"}
        if mode == "close"
        else {
            "ال",
            "بال",
            "فال",
            "وال",
            "كال",
            "لل",
            "ولل",
            "فلل",
            "وبال",
            "وكال",
            "فبال",
            "فكال",
        }
    )
    p = (
        {""}
        if mode == "close"
        else {a + b for a in ["", "و", "ف"] for b in ["", "ب", "ك", "ل"]}
    )
    return sorted(
        {a + x for a in t}
        | {
            a + x + b
            for a in p
            for b in [
                "",
                "ك",
                "ه",
                "ي",
                "نا",
                "كم",
                "هم",
                "كن",
                "هن",
                "ها",
                "كما",
                "هما",
            ]
        }
    )


MATCH = {
    rule: {t: ch for x, ch in zip(PAIR, "BR") for t in variants(x, rule)}
    for rule in MODES
}
QYA = re.compile(r"^(?:([وف])َ)?يَـ?ٰٓ?")


def separated(path):
    for s in json.loads(Path(path).read_bytes()):
        w = []
        for v in s["verses"]:
            text = " ".join(
                QYA.sub(lambda m: (m[1] or "") + "يا ", t) for t in v["text"].split()
            )
            w.extend(normalized(text.replace("ۥ", "").replace("ۦ", "")).split())
        yield f"QU{s['id']:03}", w


def add_ya(w):
    for x in w:
        if x[:3] in ("ويا", "فيا") and len(x) > 3:
            yield x[:3]
            yield x[3:]
        elif x.startswith("يا") and len(x) > 2:
            yield "يا"
            yield x[2:]
        else:
            yield x


def variant(k, w, kind, marks, record, extra):
    v = record[k[:2], kind]
    v["works"] += 1
    ix = [i for i, t in enumerate(w[:-1]) if t in marks]
    v["markers"] += len(ix)
    v["pairs"] += max(0, len(ix) - 1)
    for a, b in pairwise(ix):
        x, y = w[a + 1], w[b + 1]
        good = len(x) > 1 and x != y and not x.isdecimal() and x[::-1] == y
        close = any(z[::-1] in forms(y, "close") for z in forms(x, "close"))
        v["reverse"] += good
        v["close"] += close
        if b + 3 < len(w):
            v["complete"] += 1
            same = w[a + 3] == w[b + 3]
            v["same"] += same
            v["ayn"] += same and w[a + 3] == "اين"
            v["reverse_same"] += good and same
            v["close_same"] += close and same
            if same and (close or good):
                extra.append(
                    dict(
                        pin=k,
                        kind=kind,
                        offset=a + 1,
                        second=b + 1,
                        raw=int(good),
                        close=int(close),
                        left=" ".join(w[a : a + 6]),
                        right=" ".join(w[b : b + 6]),
                    )
                )


def check_triples(
    k, w, at, rule, xyz, mix, order, summary_rows, roll, details, allpairs
):
    panel = k[:2]
    if rule == "close" and k in {
        "BB00032",
        "BB00076",
        "BB00455",
        "BB00654",
        "BH00505",
        "BH09837",
    }:
        for n, (i, ch) in enumerate(xyz):
            details.append(
                dict(
                    pin=k,
                    n=n + 1,
                    p=at[i][0],
                    start=at[i][1],
                    form=w[i],
                    group=ch,
                    context=" ".join(w[max(0, i - 2) : i + 3]),
                )
            )
    for j, sub in enumerate(xyz):
        a, x = sub
        if j + 1 < len(xyz) and xyz[j + 1][0] - a < 10 and x != xyz[j + 1][1]:
            b = xyz[j + 1][0]
            allpairs[panel, rule]["opposed"] += 1
            if w[a] in ("الرب", "البر") and w[b] in ("الرب", "البر"):
                allpairs[panel, rule]["both_articles"] += 1
        if j + 2 < len(xyz):
            b = xyz[j + 2][0]
            if b - a < 10:
                code = "".join(t for i, t in xyz[j : j + 3])
                roll[panel, rule][code] += 1
                future = xyz[j + 3 : j + 5]
                if len(set(code)) > 1:
                    mix.append(
                        dict(
                            **location(k, at, a, b),
                            rule=rule,
                            order=code,
                            words=" ".join(w[a : b + 1]),
                            continuation="".join(t for i, t in future),
                            next_forms=" ".join(w[i] for i, t in future),
                            next_at=" ".join(idx(at[i]) for i, t in future),
                        )
                    )
        if j + 3 < len(xyz):
            b = xyz[j + 3][0]
            code = "".join(t for i, t in xyz[j : j + 4])
            for span in [16, 28]:
                t = summary_rows[panel, rule, span]
                if b - a < span:
                    t[code] += 1
                    t["total"] += 1
                    t["mixed"] += len(set(code)) > 1
            if b - a < 28 and len(set(code)) > 1:
                order.append(
                    dict(
                        **location(k, at, a, b),
                        rule=rule,
                        order=code,
                        forms=" ".join(w[i] for i, t in xyz[j : j + 4]),
                        slots=" ".join(str(i - a + 1) for i, t in xyz[j : j + 4]),
                    )
                )


def arithmetic():
    full = ("بر", "برك", "الرب")
    base = ("بر", "بر", "رب")
    out = []
    for style, row in [("stems", base), ("written", full)]:
        for double in [False, True]:
            values = [
                value(t) + int(double) * value(last[-1]) for t, last in zip(row, base)
            ]
            out.append(
                dict(
                    count=style,
                    double=double,
                    terms=list(row),
                    values=values,
                    total=sum(values),
                )
            )
    return out


def run(base, school, qfile, out):
    langs = {
        k: r.get("Language", "")
        for p in ["BB", "BH"]
        for k, r, _ in c.inv.records(base, p)
    }
    tally, vocab, roll, allpairs = [defaultdict(Counter) for _ in range(4)]
    mix, order, extra, details = [], [], [], []
    for k, w, at in documents(base, school, qfile):
        for rule in MODES:
            table = MATCH[rule]
            xyz = [(i, table[t]) for i, t in enumerate(w) if t in table]
            check_triples(
                k, w, at, rule, xyz, mix, order, tally, roll, details, allpairs
            )
        if k.startswith(("BH", "BB")):
            if langs[k] != "Per":
                variant(k, w, "excl_Per", MARKS, vocab, extra)
            if langs[k] == "Ara":
                variant(k, w, "Ara_only", MARKS, vocab, extra)
            variant(k, w, "ya_ay", MARKS | {"اي", "واي", "فاي"}, vocab, extra)
        if not k.startswith("QU"):
            variant(k, list(add_ya(w)), "attached", MARKS, vocab, extra)
        else:
            variant(k, w, "as_written", MARKS, vocab, extra)
    for k, w in separated(qfile):
        variant(k, w, "split_superscript", MARKS, vocab, extra)
    keys = ["panel", "rule"]
    outputs = {
        "mixed": mix,
        "quartets": order,
        "all-orders": summary(
            [*keys, "span"],
            tally,
            ["total", "mixed", *map("".join, product("BR", repeat=4))],
        ),
        "variants": summary(
            ["panel", "kind"],
            vocab,
            "works markers pairs complete same reverse reverse_same close close_same ayn".split(),
        ),
        "extra": extra,
        "in-context": details,
        "articles": summary(keys, allpairs, ["opposed", "both_articles"]),
    }
    for p, rows in outputs.items():
        c.write(out / (p + ".csv"), rows)
    save(out / "numbers.json", arithmetic())
    return roll, outputs


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]), HERE)
