"""Preserve the ratings as data. Verification uses the same coordinates without rerunning readers."""

from collections import Counter
from pathlib import Path
from hashlib import sha256
import sys

from distance_cases import digest
from read_screen import load
from number_lookup import write


def validate(v):
    assert v["rating"] in range(4) and v["gloss"]
    assert v["bridges"] in ("00", "01", "10", "11")
    if v["span"] is not None:
        a, b = v["span"]
        assert 1 <= a <= b <= 45 and b - a + 1 >= 7


def votes(path):
    ret = {}
    for line in path.read_text(encoding="utf8").splitlines():
        uid, s, t, gloss, issue, span, recognition = line.split("\t")
        assert uid not in ret
        v = dict(
            rating=int(s),
            bridges=t,
            gloss=gloss,
            issue=issue,
            span=None if span == "-" else list(map(int, span.split("-"))),
            recognition=recognition,
        )
        validate(v)
        ret[uid] = v
    return ret


def retained(rows):
    group = {}
    for r in rows:
        group.setdefault(r["scored_as"], r)
    return list(group.values())


def summary(rows):
    return dict(
        n=len(rows),
        different=len(retained(rows)),
        at_least_one=sum(any(v["rating"] >= 2 for v in r["readings"]) for r in rows),
        both=sum(r["both"] for r in rows),
        both_11=sum(r["sustained"] for r in rows),
        joint_marked_partial=sum(r["overlap"] is not None for r in rows),
        uid_both=[r["uid"] for r in rows if r["both"]],
        uid_overlap=[r["uid"] for r in rows if r["overlap"] is not None],
    )


def assess(folder, packet, archive=None):
    folder = Path(folder)
    inputs = load(folder / "key.json")
    report = load(packet)
    ids = [r["uid"] for r in inputs]
    assert len(set(ids)) == len(inputs) == report["n"]
    assert Counter(r["kind"] for r in inputs) == report["all"]
    linked = {}
    pages = report["pages"]
    assert len(pages) == 4
    for i, entry in enumerate(pages, 1):
        data = (folder / f"page{i}.tsv").read_text()
        assert sha256(data.encode()).hexdigest() == entry["sha256"]
        rows = dict(row.split("\t") for row in data.splitlines())
        assert len(rows) == entry["n"] == len(data.splitlines())
        selected = [r for r in inputs if r.get("page") == i]
        assert entry["types"] == Counter(r["kind"] for r in selected)
        assert len(selected) == len(rows) and {r["uid"] for r in selected} == set(rows)
        assert not set(linked).intersection(rows)
        assert len(set(r["case"] for r in selected)) == len(rows)
        if archive is None:
            readers = [votes(folder / f"{a}{i}.tsv") for a in "ab"]
            assert all(set(x) == set(rows) for x in readers)
        for r in selected:
            uid = r["uid"]
            assert uid == r["scored_as"] and rows[uid] == r["text"]
            if archive is None:
                readings = [reader[uid] for reader in readers]
            else:
                readings = archive["rows"][ids.index(uid)]["readings"]
            assert len(readings) == 2
            for v in readings:
                validate(v)
            linked[uid] = (r["text"], readings)
    assert len(linked) == report["distinct"] == len(set(r["digest"] for r in inputs))
    results = []
    for r in inputs:
        text, readings = linked[r["scored_as"]]
        assert r["text"] == text
        parts = text.split(" | ")
        assert len(parts) == 3 and all(len(t.split()) == 15 for t in parts)
        assert digest(text.replace(" | ", " ").split()) == r["digest"]
        assert len(r["positions"]) == len(set(r["positions"])) == 45 and min(r["positions"]) >= 1
        record = {k: v for k, v in r.items() if k != "text"}
        both = all(v["rating"] >= 2 for v in readings)
        sustained = both and all(v["bridges"] == "11" for v in readings)
        overlap = None
        if all(v["span"] is not None for v in readings):
            a = max(v["span"][0] for v in readings)
            b = min(v["span"][1] for v in readings)
            if b - a + 1 >= 7:
                overlap = [a, b]
        results.append(
            dict(**record, readings=readings, both=both, sustained=sustained, overlap=overlap)
        )
    out = dict(
        model="gpt-6.2-sol",
        sessions=8,
        note="Two masked AI sessions per page with shared training. Glosses and markings are observations with errors. An overlap is the intersection of two explicitly reported spans, irrespective of rating. Missing endpoints are never imputed. Sustained requires both ratings at least 2 and both marking each boundary as crossed by a specific thought. A rating refers to intelligibility and does not certify novelty, accuracy or intention.",
        totals=summary(results),
        distinct=summary(retained(results)),
        by_kind={g: summary([r for r in results if r["kind"] == g]) for g in report["all"]},
        rows=results,
    )
    if archive:
        assert out == archive
    return out


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--check":
        assess(*sys.argv[2:4], load(sys.argv[4]))
    else:
        write(assess(*sys.argv[1:3]), sys.argv[3])
