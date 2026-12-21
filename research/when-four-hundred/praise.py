"""Two hidden slots in different works, with the ordinary spelling controls in praise-plan.md."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
from corpus import HERE, read, write, save, position, corpora
from four_places import OMIT, saved_zip
from freeze import windows, duplicates
from hearing import verify, mode
from lights import prior
from named import KNOWN
from measure import signature, number, total
from parallel import insertion
from score import sign_tail

GROUPS = {
    "core": (
        "اقتداره اختياره كبريائه ظهوره قيامه امره فضله سلطانه جلاله تدبيره برهانه بيانه",
        "عظمته قدرته عنايته الطافه اياته",
    ),
    "control": (
        "اسمه نوره وجهه قلمه عرشه ذكره وحيه كلامه مقامه وعده عدله حكمه فعله حمده",
        "رحمته عزته حكمته ارادته مشيته كلمته سلطنته هيبته قوته نعمته محبته دولته حجته هدايته صنعته",
    ),
}
VOCAB = {
    t: (key, ("جل", "جلت")[n])
    for key, groups in GROUPS.items()
    for n, words in enumerate(groups)
    for t in words.split()
}
NAMES = {"الله", "الحق", "حق"}
ASSERTED = {"جل", "جلت"}
assert len(VOCAB) == 46


def excluded():
    drop = (
        {r["id"] for r in read(HERE / "named-sites.csv") if r["panel"] == "BH"}
        | OMIT
        | KNOWN
    )
    drop.update(
        "BH00001 BH01241 BH00580 BH02141 BH00290 BH01239 BH02317 BH01993 BH03113 BH03861 BH04396 BH06319 BH03524 BH00003 BH00069 BH02757 BH02251 BH02376 BH00133 BH01765 BH00094 BH07246 BH00263 BH00482 BH03636 BH00067 BH01658 BH00138 BH03838 BH04842 BH04280 BH05033 BH00600 BH00810 BH05884 BH03598 BH02103 BH03914 BH03757 BH00540 BH00425 BH00822".split()
    )
    touched = prior()
    for fn, fields in (
        ("lights-guesses", ["at"]),
        ("witness-guesses", ["anchor", "target"]),
        ("sixty-frames", ["source", "following"]),
        ("sixty-guesses", ["source", "end"]),
        ("sixty-lines", ["paragraph"]),
        ("named-echoes", ["paragraph"]),
        ("attestations", ["position"]),
        ("named-guesses.csv.gz", ["start", "target"]),
    ):
        rows = (
            saved_zip(HERE / fn) if fn.endswith(".gz") else read(HERE / (fn + ".csv"))
        )
        for r in rows:
            if not r["id"].startswith("BH"):
                continue
            for key in fields:
                for c in r[key].split():
                    n = c.split(".")[0]
                    if n.isdecimal():
                        touched.add((r["id"], int(n)))
                        if fn == "sixty-lines":
                            touched.add((r["id"], int(n) + 1))
    return drop, touched


def subset(g, k):
    if g == "BB":
        return "BB"
    return (
        "fit"
        if sha256(("praise/" + k).encode("ascii")).hexdigest()[0] < "4"
        else "evaluation"
    )


def position_key(r):
    return r["id"], tuple(map(int, r["at"].split(".")))


def first(rows, frame=False):
    seen = set()
    for r in sorted(rows, key=position_key):
        k = (r["id"], r["frame"] if frame else "")
        if k not in seen:
            yield r
            seen.add(k)


def match(rows):
    cases = list(first(rows, True))
    groups = defaultdict(list)
    for r in cases:
        groups[r["frame"], r["forecast"]].append(r)
    taken = set()
    for a in cases:
        if a["id"] in taken:
            continue
        possible = groups[a["frame"], "جل" if a["forecast"] == "جلت" else "جلت"]
        b = next(
            (r for r in possible if r["id"] > a["id"] and r["id"] not in taken), None
        )
        if b:
            taken.update([a["id"], b["id"]])
            yield a, b


def list_rows(a):
    drop, touched = excluded()
    freq = defaultdict(Counter)
    seen = Counter()
    tmp = []
    digests = set()
    for g, k, ps, lang in corpora(a.base, a.update):
        if k in drop:
            continue
        part = subset(g, k)
        seen[g + "." + part] += 1
        for n, w in ps.items():
            for j, t in enumerate(w):
                if t not in VOCAB or not j:
                    continue
                tag, word = VOCAB[t]
                if part == "fit":
                    freq[t][w[j - 1]] += 1
                    continue
                frame = w[j - 2] if j >= 2 else ""
                key = windows(w, j - 1)
                sig = signature(
                    " ".join(w[max(0, j - 6) : j - 1] + ["_"] + w[j : j + 6])
                )
                if key:
                    digests.add(key)
                tmp.append(
                    (
                        dict(
                            part=part,
                            group=g,
                            id=k,
                            at=position(n, j - 1),
                            vocab=tag,
                            frame=frame,
                            noun=t,
                            forecast=word,
                            prior=int((k, n) in touched),
                            masked=sig,
                        ),
                        key,
                        w[j - 1],
                    )
                )
    copies = duplicates(digests, a.volumes)
    modes = {t: mode(d) for t, d in freq.items()}
    table = []
    answer = {}
    for r, key, x in tmp:
        r["ordinary"] = modes.get(r["noun"], "—")
        r["check"] = "BRL" if key in copies else ("clear" if key else "short")
        table.append(r)
        answer[r["id"], r["at"]] = x
    return (
        sorted(table, key=position_key),
        answer,
        dict(coverage=seen, modes=modes, excluded=sorted(drop)),
    )


def selections(rows):
    for panel in (
        "strict",
        "unique",
        "added",
        "base",
        "unlisted",
        "exposed",
        "all",
        "BB",
    ):
        group = rows
        if panel in ("strict", "unique"):
            group = [
                r
                for r in rows
                if r["group"] == "unlisted" and not r["prior"] and r["check"] == "clear"
            ]
            if panel == "unique":
                done = set()
                unique = []
                for r in group:
                    if r["masked"] not in done:
                        unique.append(r)
                    done.add(r["masked"])
                group = unique
        elif panel == "base":
            group = [r for r in rows if r["group"] in ("unlisted", "recorded")]
        elif panel == "all":
            group = [r for r in rows if r["part"] == "evaluation"]
        else:
            group = [r for r in rows if r["group"] == panel]
        for tag in ("core", "control"):
            sub = [r for r in group if r["vocab"] == tag]
            for label in ("name", "three", "any"):
                selected = [
                    r
                    for r in sub
                    if label == "any"
                    or (
                        r["frame"] in NAMES if label == "name" else len(r["frame"]) >= 3
                    )
                ]
                yield ".".join([panel, tag, label]), selected


def predict(rows):
    pairs = []
    for key, selected in selections(rows):
        if key.endswith(".any"):
            continue
        for x, y in match(selected):
            pairs.append(
                dict(
                    test=key,
                    first=x["id"],
                    at=x["at"],
                    second=y["id"],
                    there=y["at"],
                    frame=x["frame"],
                    a=x["noun"],
                    b=y["noun"],
                    sign="+" if x["forecast"] == "جل" else "-",
                    forecast=x["forecast"] + " " + y["forecast"],
                    ordinary=x["ordinary"] + " " + y["ordinary"],
                    masked=signature(x["masked"] + y["masked"]),
                )
            )
    return pairs


def metric(rows):
    out = dict(
        n=len(rows),
        hits=sum(r["hit"] for r in rows),
        contexts=len({r["masked"] for r in rows if r["hit"]}),
    )
    for field in ("ordinary", "short", "long"):
        wins = sum(r["hit"] > r[field + "_hit"] for r in rows)
        losses = sum(r["hit"] < r[field + "_hit"] for r in rows)
        out[field] = dict(
            right=sum(r[field + "_hit"] for r in rows),
            wins=wins,
            losses=losses,
            tail=sign_tail(wins, losses),
        )
    return out


def cmp(row, words):
    actual = " ".join(words)
    return dict(
        actual=actual,
        hit=int(row["forecast"] == actual),
        ordinary_hit=int(row["ordinary"] == actual),
        short_hit=int(set(words) == {"جل"}),
        long_hit=int(set(words) == {"جلت"}),
    )


def compare(rows, pairs, ans, info, folder):
    singles = []
    double = []
    summary = {}
    for r in rows:
        answer = ans[r["id"], r["at"]]
        singles.append(
            {k: r[k] for k in ("id", "at")}
            | cmp(r, [answer])
            | dict(offered=int(answer in ASSERTED), value=total(r["noun"]) or "")
        )
    for r in pairs:
        a = ans[r["first"], r["at"]]
        b = ans[r["second"], r["there"]]
        diff = number(a, b)
        sign = int(diff == (400 if r["sign"] == "+" else -400))
        double.append(
            {k: r[k] for k in ("test", "first", "at", "second", "there")}
            | cmp(r, [a, b])
            | dict(
                delta=diff,
                signed=sign,
                residual=int(sign and not (insertion(a, b) or insertion(b, a))),
                offered=int(a in ASSERTED and b in ASSERTED),
            )
        )
    sp = [p | t for p, t in zip(rows, singles, strict=True)]
    dp = [p | t for p, t in zip(pairs, double, strict=True)]
    for key, cells in selections(sp):
        a = list(first(cells))
        offered = list(first([r for r in cells if r["offered"]]))
        out = dict(
            first=metric(a),
            all=metric(cells),
            conditional=metric(offered),
            price_names=Counter(
                "unknown"
                if r["value"] == ""
                else ("400" if r["value"] == 400 else "other")
                for r in offered
                if r["hit"]
            ),
            first_sign={
                s: metric([r for r in a if r["forecast"] == s])
                for s in sorted(ASSERTED)
            },
        )
        if not key.endswith(".any"):
            z = [r for r in dp if r["test"] == key]
            out["pair"] = dict(
                **metric(z),
                number=sum(r["signed"] for r in z),
                residual=sum(r["residual"] for r in z),
                supplied=metric([r for r in z if r["offered"]]),
                by_direction={
                    s: metric([r for r in z if r["sign"] == s]) for s in ("+", "-")
                },
            )
        summary[key] = out
    info["results"] = summary
    write(folder / "praise-answers.csv", singles)
    write(folder / "praise-both.csv", double)
    save(folder / "praise.json", info)
    print(
        "Scored",
        len(singles),
        "singles and",
        len(double),
        "potentially overlapping pairs",
    )


def main(a):
    rows, ans, info = list_rows(a)
    pairs = predict(rows)
    if not a.reveal:
        write(a.out / "praise-guesses.csv", rows)
        write(a.out / "praise-pairs.csv", pairs)
        print(
            "Saved",
            len(rows),
            "individual slots and",
            len(pairs),
            "pairs including diagnostics",
        )
        print(Counter(r["test"] for r in pairs if ".core." in r["test"]))
        return
    verify(rows, HERE / "praise-guesses.csv")
    verify(pairs, HERE / "praise-pairs.csv")
    compare(rows, pairs, ans, info, a.out)


def arguments():
    p = argparse.ArgumentParser()
    for name in ("base", "update", "volumes"):
        p.add_argument(name, type=Path)
    p.add_argument("--out", type=Path, default=HERE)
    p.add_argument("--reveal", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions on.")
    main(arguments())
