"""Reproduce all role, exact word and last-letter comparisons using the frozen votes."""

from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

from frames import c, HERE
from packets import CAL

ARMS = ("real", "local", "borrowed")


def validated():
    votes = {}
    for reader in ("G1", "G2", "C", *(f"R{i}" for i in range(1, 7))):
        for row in c.read(HERE / "votes" / (reader + ".csv")):
            assert (reader, row["code"]) not in votes
            votes[reader, row["code"]] = row
    key = c.read(HERE / "packets.csv")
    assert len(key) == len(votes) == 312
    assert set(votes) == {(r["reader"], r["code"]) for r in key}
    codes = defaultdict(dict)
    checks = []
    for item in key:
        uid, reader, code, arm = map(item.get, ("id", "reader", "code", "condition"))
        v = votes[reader, code]
        if arm == "annotate":
            codes[uid][reader] = v
        elif arm == "check":
            gold = CAL[int(uid[-1]) - 1][1]
            checks.append(
                dict(
                    reader=reader,
                    item=uid,
                    role=v["role"],
                    intended=gold,
                    same=int(v["role"] == gold),
                )
            )
        else:
            assert arm in ARMS and v["role"] in ("S", "O", "U")
            label = str(1 + (int(reader[-1]) > 3)) + "_" + arm
            assert label not in codes[uid]
            codes[uid][label] = dict(reader=reader, **v)
    assert len(codes) == 32 and len(checks) == 24
    assert all(len(v) == 9 for v in codes.values())
    return codes, checks


def summary(answers):
    raw, checks = validated()
    rows = []
    for s in c.read(HERE / "screen.csv"):
        if s["status"] != "paired":
            continue
        uid = s["id"]
        d = raw[uid]
        answer = answers[uid]
        both = [d[key] for key in ("G1", "G2")]
        ok = (
            all(x["finite"] == "V" for x in both)
            and both[0]["role"] == both[1]["role"]
            and both[0]["role"] in ("O", "S")
        )
        target = both[0]["role"] if ok else "U"
        for panel in (1, 2):
            for arm in ARMS:
                v = d[f"{panel}_{arm}"]
                role = v["role"]
                guess = c.inv.normalize(v["guess"]) or "?"
                end = int(answer.endswith("ت"))
                rule = int(role == "O" and s["suffix"] == "ك") if role != "U" else -1
                truth_rule = int(target == "O" and s["suffix"] == "ك")
                rows.append(
                    dict(
                        id=uid,
                        pair=int(s["pair"]),
                        address=int(s["address"]),
                        suffix=s["suffix"],
                        clause=d["C"]["class"],
                        ref1=both[0]["role"],
                        ref2=both[1]["role"],
                        target=target,
                        answer=answer,
                        panel=panel,
                        arm=arm,
                        reader=v["reader"],
                        code=v["code"],
                        role=role,
                        guess=guess,
                        recognized=v["recognized"],
                        exact=int(guess == answer),
                        role_hit=int(ok and role == target),
                        actual_t=end,
                        predicted_t=rule,
                        letter_hit=int(rule == end),
                        gold_rule=truth_rule if ok else -1,
                        suffix_rule=int(s["suffix"] == "ك"),
                    )
                )
    assert len(rows) == 192
    return rows, checks


def diagnostic(rows, predictor):
    return dict(
        n=len(rows),
        yes=sum(r[predictor] == 1 for r in rows),
        unknown=sum(r[predictor] == -1 for r in rows),
        false_positives=sum(r[predictor] == 1 and not r["actual_t"] for r in rows),
        missed_t=sum(r[predictor] != 1 and r["actual_t"] for r in rows),
        correct=sum(r["actual_t"] == r[predictor] for r in rows),
    )


def comparison(rows, control):
    pair_scores = defaultdict(int)
    one_site = defaultdict(int)
    for r in rows:
        if r["arm"] not in ("real", control):
            continue
        d = r["role_hit"] * (1 if r["arm"] == "real" else -1)
        pair_scores[r["pair"], r["panel"]] += d
        one_site[r["id"], r["panel"]] += d
    diffs = list(pair_scores.values())
    return dict(
        pair_panels=len(pair_scores),
        net=sum(diffs),
        panel_differences=[
            sum(v for (j, p), v in pair_scores.items() if p == i) for i in (1, 2)
        ],
        wins=sum(v > 0 for v in one_site.values()),
        losses=sum(v < 0 for v in one_site.values()),
        ties=sum(v == 0 for v in one_site.values()),
        cluster_differences=diffs,
    )


def signed_tail(diffs):
    dist = Counter({0: 1})
    for value in diffs:
        fresh = Counter()
        for s, count in dist.items():
            fresh[s + value] += count
            fresh[s - value] += count
        dist = fresh
    return sum(count for s, count in dist.items() if s >= sum(diffs)) / sum(
        dist.values()
    )


def describe(rows, primary=False):
    n = len(rows) // 6
    pairs = len({r["pair"] for r in rows})
    assert len(rows) == n * 6
    counts = {}
    for arm in ARMS:
        sub = [r for r in rows if r["arm"] == arm]
        counts[arm] = dict(
            n=len(sub),
            actual_roles=Counter(r["target"] for r in sub),
            role=sum(r["role_hit"] for r in sub),
            exact=sum(r["exact"] for r in sub),
            guesses=sum(r["guess"] != "?" for r in sub),
            unknown=sum(r["role"] == "U" for r in sub),
            panels=[sum(r["role_hit"] for r in sub if r["panel"] == p) for p in (1, 2)],
            ending=diagnostic(sub, "predicted_t"),
        )
    once = [r for r in rows if r["arm"] == "real" and r["panel"] == 1]
    diff = {arm: comparison(rows, arm) for arm in ("local", "borrowed")}
    if primary and pairs >= 8:
        for d in diff.values():
            d["one_sided"] = signed_tail(d["cluster_differences"])
    return dict(
        sites=n,
        pairs=pairs,
        conditions=counts,
        comparisons=diff,
        letter_baselines=dict(
            never_t=sum(not r["actual_t"] for r in once),
            always_subject=sum(r["target"] == "S" for r in once),
            t_given_reference=diagnostic(once, "gold_rule"),
            suffix=diagnostic(once, "suffix_rule"),
        ),
    )


def score(rows, checks):
    known = [r for r in rows if r["target"] != "U"]
    first = [r for r in rows if r["panel"] == 1 and r["arm"] == "real"]
    total = dict(
        sites=len(first),
        clause_types=Counter(r["clause"] for r in first),
        reference=Counter(r["ref1"] + r["ref2"] for r in first),
        recognized=Counter(r["recognized"] for r in rows),
        calibration=dict(
            count=len(checks),
            same=sum(r["same"] for r in checks),
            by_reader=Counter(r["reader"] for r in checks if r["same"]),
        ),
        primary=describe([r for r in known if r["clause"] == "F"], True),
        agreed=describe(known),
        address=describe([r for r in known if r["address"]]),
        all_word_matches={
            arm: sum(r["exact"] for r in rows if r["arm"] == arm) for arm in ARMS
        },
    )
    return total


def run(directory, output):
    # The public items use only short normalized answers. Rebuild full Arabic packets using packets.py.
    if directory:
        assert (directory / "packets.csv").read_bytes() == (
            HERE / "packets.csv"
        ).read_bytes()
        assert (directory / "screen.csv").read_bytes() == (
            HERE / "screen.csv"
        ).read_bytes()
        answers = {
            r["id"]: r["answer"]
            for r in json.loads((directory / "items.json").read_bytes())
            if r["status"] == "paired"
        }
    else:
        answers = json.loads((HERE / "answers.json").read_bytes())
    assert len(answers) == 32
    rows, checks = summary(answers)
    s = score(rows, checks)
    output.mkdir(parents=True, exist_ok=True)
    c.save(output / "answers.json", answers)
    c.save(output / "scores.json", s)
    c.write(output / "results.csv", rows)
    c.write(output / "check-items.csv", checks)
    for k in ("primary", "agreed", "address"):
        d = s[k]
        print(
            k,
            d["sites"],
            d["pairs"],
            {
                a: [v["role"], v["exact"], v["panels"], v["unknown"]]
                for a, v in d["conditions"].items()
            },
        )
        print([(v["net"], v["wins"], v["losses"]) for v in d["comparisons"].values()])
    print(s["calibration"], s["all_word_matches"], s["agreed"]["letter_baselines"])
    print({arm: v["ending"] for arm, v in s["agreed"]["conditions"].items()})


if __name__ == "__main__":
    run(Path(sys.argv[2]) if len(sys.argv) > 2 else None, Path(sys.argv[1]))
