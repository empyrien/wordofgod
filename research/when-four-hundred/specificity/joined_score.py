"""Open only the saved joined particles and compare whole words first."""

from collections import Counter, defaultdict
from math import comb
from joined import args, records, eligible, saved_zip, save_zip, save, signature, value


def first(rows, key):
    seen = set()
    for r in rows:
        if r[key] not in seen:
            yield r
            seen.add(r[key])


def paired(rows, name):
    good = bad = same = 0
    for r in rows:
        a = r["actual"]
        new = a == r["guess"]
        ref = a == r[name]
        if new and ref:
            same += 1
        elif new:
            good += 1
        elif ref:
            bad += 1
    n = good + bad
    num = sum(comb(n, j) for j in range(bad + 1))
    return dict(hits=same + bad, wins=good, losses=bad, together=same, tail=num / 2**n)


def score(rows):
    return dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        unique_masks=len({r["mask"] for r in rows}),
        exact=sum(r["guess"] == r["actual"] for r in rows),
        price=sum(r["expected"] == r["observed"] for r in rows),
        unpriced=sum(not r["observed"] for r in rows),
        control={
            key: paired(rows, key)
            for key in ["ordinary", "base", "front", "end", "donor"]
        },
    )


def summarize(rows):
    return dict(
        all=score(rows),
        first=score(list(first(rows, "id"))),
        contexts=score(list(first(rows, "mask"))),
    )


def collect(opt):
    table = saved_zip(opt.out / "joined-guesses.csv.gz")
    by = defaultdict(list)
    for r in table:
        by[r["id"]].append(r)
    for group, k, ps, lang in records(opt):
        if k not in by:
            continue
        assert eligible(group, k)
        for r in by.pop(k):
            n, idx = map(int, r["at"].split("."))
            j = idx - 1
            w = ps[n]
            assert r["cue"] == w[j - 1] and r["following"] == " ".join(
                w[j + 1 : j + 1 + int(r["gap"])]
            )
            assert r["mask"] == signature(
                " ".join(w[max(0, j - 5) : j] + ["_"] + w[j + 1 : j + 6])
            )
            r["actual"] = w[j]
            r["observed"] = str(value(w[j]) or "")
            r["front"] = "ت" + r["base"]
            r["end"] = r["base"] + "ت"
    assert not by
    return table


def aggregate(rows):
    pairedsites = defaultdict(list)
    for r in rows:
        pairedsites[(r["id"], r["at"], r["gap"])].append(r)
    data = defaultdict(list)
    for r in rows:
        matches = pairedsites[(r["id"], r["at"], r["gap"])]
        assert len(matches) in (1, 2)
        key = r["source"] + r["gap"]
        data[key].append(r)
        if len(matches) == 2:
            agree = matches[0]["guess"] == matches[1]["guess"]
            data[key + ("_agree" if agree else "_disagree")].append(r)
    results = {}
    for k, rr in data.items():
        parts = defaultdict(list)
        for r in rr:
            for name, on in (
                ("full", True),
                ("unmarked", r["unmarked"] == "1"),
                ("strict", r["strict"] == "1"),
            ):
                if on:
                    for q in [
                        name,
                        name + "_sign" + r["change"],
                        name + "_" + r["cue"],
                        name + "_control_" + r["backoff"],
                    ]:
                        parts[q].append(r)
        results[k] = {part: summarize(v) for part, v in parts.items()}
    return results


def main(opts):
    rows = collect(opts)
    ans = [
        {k: r[k] for k in ("id", "at", "source", "gap", "actual", "observed")}
        for r in rows
    ]
    save_zip(opts.out / "joined-answers.csv.gz", ans)
    data = aggregate(rows)
    save(opts.out / "joined-results.json", data)
    for k in ("BB2", "BH2", "BB2_agree", "BB1", "BH1"):
        for g in ("full", "strict", "strict_sign400", "strict_sign-400"):
            if g not in data.get(k, {}):
                continue
            a = data[k][g]["first"]
            print(
                k,
                g,
                a["n"],
                a["exact"],
                a["price"],
                {f: c["hits"] for f, c in a["control"].items()},
            )
    print(
        "Strict matched words by donor",
        Counter(
            (r["source"], r["gap"], r["change"])
            for r in rows
            if r["guess"] == r["actual"] and r["strict"] == "1"
        ),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    main(args())
