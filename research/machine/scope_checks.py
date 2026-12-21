"""Follow-up to the first scope search. See scope-extra-plan.md."""

import sys
import json
import re
import gzip
from pathlib import Path
from collections import defaultdict
from scope import (
    HERE,
    bare,
    operand,
    symbol,
    val,
    tokens,
    MARK,
    paragraphs,
    records,
    family,
)

# Record general mentions separately from syntactically governed ones.
AL = re.compile(r"(?<!\S)([وف]?(?:(?:مع|با|ب) ?)?(?:ال)?الف) و ?(?:ال)?لام(?!\S)")
GOV = re.compile(r"[وف]?(?:(?:مع|با|ب) ?)(?:ال)?الف")


def cues(w):
    s = " ".join(w)
    for m in AL.finditer(s):
        i = s[: m.start()].count(" ")
        j = i + len(m.group().split())
        name = w[i - 1] if i > 0 else ""
        if name.isalpha() and GOV.fullmatch(m[1]):
            yield [i + 1, j, m[0], bare(name)]
        else:
            yield [i + 1, j, m[0], None]


def revise(w, i):
    if i + 2 < len(w) and w[i + 1] == "اسمنا":
        return operand(w[: i + 1] + ["اسم"] + w[i + 2 :], i)
    if (
        i + 3 < len(w)
        and w[i + 1] == "حرف"
        and w[i + 2].rstrip("ٴ") in ("مبارك", "مباركه", "مباركة")
        and symbol(w[i + 3])
    ):
        r = operand(w[: i + 2] + w[i + 3 :], i)
        r["end"] += 1
        return r


def scale(w):
    # The count of the classes (zay) precedes the seven shares in the Aqdas.
    parts = [
        val(symbol(w[i + 1]))
        for i, t in enumerate(w[:-1])
        if t == "كتاب" and symbol(w[i + 1])
    ]
    shares = []
    for i, t in enumerate(w):
        if not MARK.fullmatch(t):
            continue
        r = operand(w, i)
        if r is None:
            continue
        if r["operand"] == "ز" and not shares:
            continue
        m = r["modes"]
        m["add_waw"] = (
            m["scope"] + 6 * (len(r["operand"]) - 1)
            if r["kind"] == "letter"
            else m["scope"]
        )
        m["spelled"] = sum(val(bare(t)) for t in r["form"].split() if t != "و")
        # Do not consume the following connector when comparing a one-token overrun.
        b = r["end"]
        if b < len(w):
            m["overrun"] = m["scope"] + val(w[b])
        shares.append([r["form"], m])
    assert len(parts) == len(shares) == 7
    targets = [60 * v for v in parts]
    return dict(
        parts=parts,
        targets=targets,
        shares=shares,
        hits={
            mode: sum(m.get(mode) == t for (_, m), t in zip(shares, targets))
            for mode in shares[0][1]
        },
        total=sum(targets),
    )


def study(folder):
    ar = defaultdict(list)
    extended = []
    impacts = []
    scale_d = {}
    readings = {}
    for k, _, raw in records(folder):
        if k != family(k):
            continue
        live = []
        for n, t in enumerate(paragraphs(raw), 1):
            w = tokens(t)
            if (k, n) in [("BH00001", 21), ("BB00020", 196)]:
                scale_d[k] = scale(w)
            if (k, n) in [("BH01307", 4), ("BH00069", 10)]:
                s = " ".join(w)
                readings[k] = dict(
                    eight=s.count("هشت شصت"),
                    nine=s.count("نه شصت"),
                    number=s.count("عدد تاء و فاء"),
                )
            live = [x for x in live if n - x[0] <= 1]
            if "الف" in t or "لام" in t or "الف" in " ".join(w):
                for start, end, cue, name in cues(w):
                    ar[k[:2]].append([k, n, start, end, cue, name])
                    if name:
                        live.append((n, end, name))
            for i, tok in enumerate(w):
                if not MARK.fullmatch(tok):
                    continue
                r = operand(w, i)
                if r is None:
                    continue
                nr = revise(w, i)
                if nr:
                    extended.append(
                        [
                            k,
                            n,
                            i + 1,
                            r["form"],
                            r["modes"]["scope"],
                            nr["operand"],
                            nr["modes"]["scope"],
                        ]
                    )
                for p, b, key in live:
                    if p == n and i < b:
                        continue
                    new = nr or r
                    ordinary = new["modes"]["scope"]
                    if new["kind"] == "letter":
                        continue
                    same = key == new["operand"]
                    word = new["operand"]
                    impacts.append(
                        [
                            k,
                            n,
                            i + 1,
                            p,
                            b,
                            key,
                            word,
                            ordinary,
                            val("ال" + word) if same else ordinary,
                            val("ال" + word),
                        ]
                    )
    assert scale_d["BH00001"]["targets"] == scale_d["BB00020"]["targets"]
    return dict(
        mentions=dict(ar),
        extensions=extended,
        effects=impacts,
        scale=scale_d,
        persian=readings,
    )


def review():
    rows = json.loads(gzip.decompress((HERE / "scope-positions.json.gz").read_bytes()))
    chains = [
        (r["k"], r["p"], r["i"], r["form"], r["modes"]["scope"])
        for r in rows
        if r["kind"] == "letter" and len(r["operand"]) > 1 and r["k"].startswith("BH")
    ]
    assert len(chains) == 10
    return chains


def run(folder, out):
    d = study(folder)
    d["chains"] = review()
    (out / "scope-checks.json").write_text(
        json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    )
    print(d["extensions"][:15], d["effects"][:12], d["persian"])
    print({k: (len(v), sum(bool(t[-1]) for t in v)) for k, v in d["mentions"].items()})
    for k, v in d["scale"].items():
        print(k, v["hits"])


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
