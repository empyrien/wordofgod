"""Two readings of 'from the horizon', with subject masked or given. See horizon-plan.md."""

import argparse
from collections import defaultdict, Counter
from hashlib import sha256
from pathlib import Path
from corpus import corpora, HERE, save, write, read, position
from dots import flags
from freeze import windows, duplicates
from measure import signature
from hearing import verify, mode

QUOTE = "اذا اشرقت شمس البهاء عن افق البقا".split()
SEEN = {"BH03524", "BH00004"}
CORE = {"شمس", "نور"}
EXTRA = {
    "-": "برق ضياء سنا بدر قمر كوكب نجم نير سراج فجر شعاع هلال مصباح وجه جمال بهاء",
    "+": "شموس انوار كواكب انجم اقمار اضواء اشعة نجوم مصابيح بروق طلعة غرة نجمة زهرة اية راية",
}
LIGHTS = {
    p + t: (sign, "extended")
    for sign, words in EXTRA.items()
    for t in words.split()
    for p in ("", "ال")
}
LIGHTS.update({"شمس": ("+", "core"), "نور": ("-", "core")})
CUES = {"البهاء", "الجود", "التوحيد"}
P = {"من", "عن"}
ALT = ("طلع", "ظهر", "سطع", "لاح")
V = {"-": "اشرق", "+": "اشرقت"}
N = {"-": "نور", "+": "شمس"}


def config(w):
    for i, s in enumerate(w):
        if s != "افق" or not i or w[i - 1] not in P:
            continue
        if i >= 4:
            yield i - 4, i - 3, i - 2, i - 1, "direct"
        if i >= 2 and i + 3 < len(w):
            yield i - 2, i + 2, i + 3, i - 1, "inverted"


def calibration(w, ordinary):
    for j in range(1, len(w)):
        if w[j] not in LIGHTS:
            continue
        ordinary["direct", w[j], ""][w[j - 1]] += 1
        if j >= 4 and w[j - 3] in P:
            ordinary["inverted", w[j], w[j - 3]][w[j - 4]] += 1


def pairings(cases):
    buckets = defaultdict(list)
    for row in cases:
        if row["kind"] == "outside":
            continue
        for sub in (row["kind"], "any" if row["kind"] != "pair" else "familiar"):
            if sub != "familiar" or row["familiar"]:
                buckets[row["id"], sub].append(row)
    for (k, sub), rows in sorted(buckets.items()):
        first = rows[0]
        for second in rows[1:]:
            if second["sign"] == first["sign"] or (
                second["para"] == first["para"] and second["index"] <= first["last"]
            ):
                continue
            yield dict(
                id=k,
                arm=sub,
                first=first["at"],
                second=second["at"],
                first_subject=first["where"],
                second_subject=second["where"],
                group=first["group"],
                oldlight=max(first["oldlight"], second["oldlight"]),
                prior=max(first["prior"], second["prior"]),
                strict=min(first["strict"], second["strict"]),
                sign=second["sign"],
                guess=" | ".join([first["guess"], second["guess"]]),
                ordinary=" | ".join([first["ordinary"], second["ordinary"]]),
            )
            break


def fit(k):
    return sha256(("horizon/" + k).encode("ascii")).hexdigest()[0] < "4"


def proposals(w):
    """Yield the unconditioned test first at each horizon. Never use Y or Z to choose it."""
    occupied = set()
    for i, j, g, p, layout in config(w):
        occupied.add(j)
        if len(w[g]) >= 5 and w[g].startswith("ال"):
            yield i, j, g, p, layout, "pair", "-" if w[g] == "التوحيد" else "+"
        if w[j] in LIGHTS:
            sign, kind = LIGHTS[w[j]]
            yield i, j, g, p, layout, kind, sign
    for j in range(1, len(w)):
        if j in occupied or w[j] not in LIGHTS:
            continue
        yield j - 1, j, None, None, "other", "outside", LIGHTS[w[j]][0]


def collect(a):
    black, seen = flags()
    for r in read(HERE / "dots-guesses.csv"):
        seen.add((r["id"], int(r["at"].split(".")[0])))
    lights = {
        (r["id"], p) for r in read(HERE / "lights-guesses.csv") for p in r["at"].split()
    }
    ordinary = defaultdict(Counter)
    bab = defaultdict(Counter)
    size = Counter()
    temp = []
    keys = set()
    answers = {}
    skip = []
    for group, k, ps, lang in corpora(a.base, a.update):
        if k in SEEN:
            continue
        is_fit = fit(k)
        size[
            group + ("." + ("fit" if is_fit else "eval") if group != "BB" else "")
        ] += 1
        # Exclude any paragraph repeating the full quotation before choosing eligible slots.
        for n, w in ps.items():
            if group == "BB":
                if k != "BB00365":
                    for i, j, g, p, layout in config(w):
                        if len(w[g]) >= 5 and w[g].startswith("ال"):
                            bab[layout, w[p]][w[i] + " " + w[j]] += 1
                continue
            if any(t == QUOTE[0] and w[d : d + 7] == QUOTE for d, t in enumerate(w)):
                skip.append([k, n])
                continue
            if is_fit:
                calibration(w, ordinary)
                continue
            other = set()
            for i, j, g, p, layout, kind, sign in proposals(w):
                if kind == "outside":
                    if w[j] in other:
                        continue
                    other.add(w[j])
                double = kind == "pair"
                idx = [i, j] if double else [i]
                bits = [windows(w, z) for z in idx] if layout != "other" else []
                keys.update(key for key in bits if key)
                pre = w[p] if p is not None else ""
                complement = w[g] if g is not None else ""
                at, where = position(n, i), position(n, j)
                actual = " ".join(w[z] for z in idx)
                terms = w[max(0, i - 4) : max(j, i) + 6]
                offset = max(0, i - 4)
                for z in idx:
                    terms[z - offset] = "_"
                row = dict(
                    group=group,
                    id=k,
                    para=n,
                    index=i + 1,
                    last=max(i, j, g or 0, (p or 0) + 1) + 1,
                    layout=layout,
                    kind=kind,
                    at=at,
                    where=where,
                    link=pre,
                    familiar=int(complement in CUES),
                    cue=complement if complement in CUES else "",
                    subject="" if double else w[j],
                    sign=sign,
                    guess=V[sign] + (" " + N[sign] if double else ""),
                    prior=int((k, n) in seen),
                    known=int(k in black),
                    oldlight=int(any((k, position(n, z)) in lights for z in idx)),
                    masked=signature(" ".join(terms)),
                )
                temp.append((row, bits))
                key = (k, layout, kind, at)
                assert key not in answers
                answers[key] = actual
    tab = []
    overlap = duplicates(keys, a.volumes)
    for row, bits in temp:
        layout = row["layout"]
        row["check"] = (
            "n/a"
            if not bits
            else "BRL"
            if any(t in overlap for t in bits)
            else "clear"
            if all(bits)
            else "short"
        )
        row["strict"] = int(
            row["group"] == "unlisted"
            and not row["known"]
            and not row["prior"]
            and row["check"] == "clear"
        )
        row["ordinary"] = (
            mode(bab[layout, row["link"]])
            if row["kind"] == "pair"
            else mode(
                ordinary[
                    "inverted" if layout == "inverted" else "direct",
                    row["subject"],
                    row["link"] if layout == "inverted" else "",
                ]
            )
        )
        tab.append(row)
    tab.sort(key=lambda r: (r["id"], r["para"], r["index"], r["where"], r["kind"]))
    pair = list(pairings(tab))
    return (
        tab,
        pair,
        answers,
        dict(
            sizes=size,
            quotes=sorted(skip),
            bab={" ".join(k): dict(v) for k, v in bab.items() if v},
        ),
    )


def main(a):
    tab, pairs, ans, info = collect(a)
    if not a.reveal:
        write(a.out / "horizon-guesses.csv", tab)
        write(
            a.out / "horizon-pairs.csv",
            pairs,
            fields=[
                "id",
                "arm",
                "first",
                "second",
                "first_subject",
                "second_subject",
                "group",
                "oldlight",
                "prior",
                "strict",
                "sign",
                "guess",
                "ordinary",
            ],
        )
        print("Forecasts by rule", Counter((r["layout"], r["kind"]) for r in tab))
        print("Strict", Counter((r["layout"], r["kind"]) for r in tab if r["strict"]))
        print("Paired", Counter(r["arm"] for r in pairs))
        return
    verify(tab, HERE / "horizon-guesses.csv")
    verify(pairs, HERE / "horizon-pairs.csv")
    from horizon_scores import score

    results, single, both = score(tab, pairs, ans)
    write(a.out / "horizon-answers.csv", single)
    write(a.out / "horizon-both.csv", both)
    save(a.out / "horizon.json", dict(**info, results=results))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for n in ("base", "update", "volumes"):
        ap.add_argument(n, type=Path)
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--reveal", action="store_true")
    main(ap.parse_args())
