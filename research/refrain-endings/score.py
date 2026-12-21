"""Score the prespecified reader and agreement gates. Keep the two controls separate."""

from collections import Counter
from math import comb
from pathlib import Path
import sys

from choose import c, LANGUAGES, SPLITS, HERE
from agree import both, items, joint_code
from prepare import ARMS


def compare(cases, arm):
    dist = Counter()
    for v in cases:
        if v["end_text"] == v[arm + "_text"]:
            dist["identical"] += 1
            continue
        difference = v["end"] - v[arm]
        dist[{0: "tied", 1: "wins", -1: "losses"}[difference]] += 1
    n = dist["wins"] + dist["losses"]
    return dict(
        n=len(cases),
        wins=dist["wins"],
        losses=dist["losses"],
        ties=dist["tied"] + dist["identical"],
        same_text=dist["identical"],
        tail=sum(comb(n, i) for i in range(dist["wins"], n + 1)) / 2**n,
    )


def make():
    groups = items()
    verdicts = {r["case"]: r for r in c.read(HERE / "agreement.csv")}
    assert set(verdicts) == {joint_code(pair) for pair in groups.values() if both(pair)}
    assert all(v["agree"] in ("yes", "no") for v in verdicts.values())
    rows = []
    for (k, arm), pair in sorted(groups.items()):
        a, b = pair[1], pair[2]
        code = joint_code(pair)
        rows.append(
            dict(
                case=code,
                pin=k,
                half=a[0]["half"],
                language=a[0]["language"],
                version=arm,
                digest=a[0]["digest"],
                first=a[1]["grade"],
                second=b[1]["grade"],
                both=int(both(pair)),
                agreed=int(code in verdicts and verdicts[code]["agree"] == "yes"),
            )
        )
    good = {}
    for r in rows:
        if r["version"] == "plain":
            continue
        t = good.setdefault(
            r["pin"], dict(pin=r["pin"], half=r["half"], language=r["language"])
        )
        t[r["version"]] = r["agreed"]
        t[r["version"] + "_text"] = r["digest"]
    outcomes = {}
    for label in ("all", *SPLITS, *LANGUAGES):
        cases = [r for r in rows if label in ("all", r["half"], r["language"])]
        families = [
            v for v in good.values() if label in ("all", v["half"], v["language"])
        ]
        outcomes[label] = dict(
            eligible_families=len(families),
            distinguishable=sum(
                len({v[x + "_text"] for x in ARMS}) == 3 for v in families
            ),
            by_arm={
                arm: dict(
                    n=len([r for r in cases if r["version"] == arm]),
                    votes=Counter(
                        r[panel]
                        for r in cases
                        if r["version"] == arm
                        for panel in ("first", "second")
                    ),
                    jointly=sum(r["both"] for r in cases if r["version"] == arm),
                    same_reading=sum(r["agreed"] for r in cases if r["version"] == arm),
                )
                for arm in (*ARMS, "plain")
            },
            nearby=compare(families, "near"),
            reordered=compare(families, "mixed"),
        )
    return rows, outcomes


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    detail, counts = make()
    c.save(out / "scores.json", counts)
    c.write(out / "results.csv", detail)
    for label, d in counts.items():
        print(
            label,
            {
                a: (x["n"], x["jointly"], x["same_reading"])
                for a, x in d["by_arm"].items()
            },
        )
    print(counts["all"]["nearby"], counts["all"]["reordered"])
