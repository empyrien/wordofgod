"""Audit the four masked pages, keeping each reader's own parse and open edges."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from read_screen import load
from number_lookup import write
from distance_cases import digest


def assess(folder, report, previous=None):
    floor = Path(folder)
    keys = load(floor / "key.json")
    sheets = load(report)["sheets"]
    out = {}
    sums = {}
    assert set(keys) == set(sheets) == {"a8", "a22", "b8", "b22"}
    for page, items in keys.items():
        width = int(page[1:])
        q = floor / (page + ".tsv")
        assert sha256(q.read_bytes()).hexdigest() == sheets[page]["sha256"]
        data = dict(line.split("\t") for line in q.read_text().splitlines())
        if previous is None:
            rows = {}
            for line in (floor / (page + "-votes.tsv")).read_text(encoding="utf-8").splitlines():
                uid, score, gloss, issue, span = line.split("\t")
                assert uid not in rows
                rows[uid] = dict(rating=int(score), gloss=gloss, issue=issue, span=span)
        else:
            rows = {i["uid"]: i["vote"] for i in previous["readers"][page]}
        assert len(rows) == len(items) == len(data) == sheets[page]["n"] == 39
        assert Counter(r["kind"] for r in items) == sheets[page]["kinds"]
        ret = []
        for r in items:
            uid = r["uid"]
            assert (
                len(data[uid].split()) == width == len(set(r["positions"])) == len(r["positions"])
            )
            assert r["digest"] == digest(data[uid].split())
            v = rows[uid]
            assert v["rating"] in range(4) and v["gloss"]
            if v["span"] != "-":
                i, j = map(int, v["span"].split("-"))
                assert 1 <= i <= j <= width and j - i >= 4
            ret.append(dict(**r, vote=v))
        out[page] = ret
        focal = next(r["vote"]["rating"] for r in ret if r["kind"] == "focal")
        summaries = {}
        for g in sheets[page]["kinds"]:
            a = [r["vote"]["rating"] for r in ret if r["kind"] == g]
            summaries[g] = dict(
                n=len(a),
                ge2=sum(x >= 2 for x in a),
                ge_focal=sum(x >= focal for x in a),
                equal=sum(x == focal for x in a),
                distribution=[a.count(j) for j in range(4)],
            )
        sums[page] = dict(focal=focal, by_kind=summaries)
    comparisons = {}
    for width in (8, 22):
        rows = [r for page in (f"a{width}", f"b{width}") for r in out[page]]
        members = {
            g: {r["case"]: r for r in rows if r["kind"] == g} for g in ("ordinary", "switched")
        }
        a, b = members.values()
        assert len(a) == 24 and set(a) == set(b)
        details = []
        for k in sorted(a):
            details.append(
                dict(
                    case=k,
                    intact=a[k]["vote"]["rating"],
                    alternative=b[k]["vote"]["rating"],
                    same_words=a[k]["digest"] == b[k]["digest"],
                )
            )
        comp = {}
        for subgroup, subset in [
            ("all", details),
            ("historical", [r for r in details if r["case"].startswith("distance-BH")]),
            ("composed", [r for r in details if r["case"].startswith("distance-P")]),
        ]:
            comp[subgroup] = dict(
                n=len(subset),
                intact=sum(r["intact"] >= 2 for r in subset),
                alternative=sum(r["alternative"] >= 2 for r in subset),
                wins=sum(r["intact"] > r["alternative"] for r in subset),
                ties=sum(r["intact"] == r["alternative"] for r in subset),
                same=sum(r["same_words"] for r in subset),
            )
        comparisons[str(width)] = dict(groups=comp, cases=details)
    response = dict(
        model="gpt-6.2-sol",
        sessions=4,
        note="Separate AI sessions with shared training. The original and altered prose versions are in different panels and judged by different readers. The local variants and the candidate are visible together. Ratings are literal reader observations, including possible disagreements with the stated rubric. A partial span does not account for the rest of the words.",
        results=sums,
        prose=comparisons,
        readers=out,
    )
    if previous is not None:
        assert response == previous
    return response


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--check":
        assess(*sys.argv[2:4], load(sys.argv[4]))
    else:
        write(assess(*sys.argv[1:3]), sys.argv[3])
