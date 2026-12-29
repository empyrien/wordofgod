"""Repeat the complete comparison without a stage label in the reader's directory."""

from collections import defaultdict, Counter
from pathlib import Path
import shutil
import sys

from blind import results
from sample_texts import table, write, tag


def prepare(out, private):
    cases = table(out, "rearranged-key")
    rows = []
    for task in table(out, "rearranged-tasks"):
        a = task["name"]
        b = a.replace("rearranged", "neutral")
        src = private / (a + ".txt")
        assert tag(src.read_text(encoding="utf8")) == task["sha256"]
        shutil.copyfile(src, private / (b + ".txt"))
        rows.append([b, task["pile"], task["panel"], task["rows"], task["sha256"]])
    write(out, "neutral-tasks", "name pile panel rows sha256", rows)
    write(
        out,
        "neutral-cases",
        "id pile item arm",
        [[r[k] for k in ("id", "pile", "item", "arm")] for r in cases],
    )


def report(out):
    original = results(out, "rearranged")
    raw = table(out, "neutral-grades")
    tasks = table(out, "neutral-tasks")
    cases = table(out, "neutral-cases")
    seen = {r["packet"]: r for r in table(out, "neutral-sessions")}
    second = {}
    assert len(tasks) == len(seen) == 96 and len(cases) == 208
    for request in tasks:
        n = request["name"]
        assert seen[n]["prompt"] == request["sha256"]
        ids = {r["id"] for r in cases if r["pile"] == request["pile"]}
        grades = [r for r in raw if r["packet"] == n]
        assert len(grades) == len(ids) == int(request["rows"])
        assert ids == {r["id"] for r in grades}
        for r in grades:
            assert r["panel"] == request["panel"] and r["score"] in set("0123")
            second[r["id"], r["panel"]] = int(r["score"])
    assert len(second) == len(raw) == 2 * len(original)
    counts = defaultdict(Counter)
    rows = []
    for item, arm in sorted(original):
        rec = original[item, arm]
        code = rec["id"]
        a, b = [second[code, j] for j in ("1", "2")]
        old = rec["pass"]
        new = int(a == b == 3)
        delta = int(a != rec["left"]) + int(b != rec["right"])
        counts[arm].update(
            dict(
                n=1,
                original=old,
                repeat=new,
                both=old * new,
                changes=int(new != old),
                grades_changed=delta,
            )
        )
        rows.append([code, item, arm, rec["left"], rec["right"], a, b, old, new])
    write(
        out,
        "neutral-review",
        "id item arm first1 first2 repeat1 repeat2 first_pass second_pass",
        rows,
    )
    write(
        out,
        "neutral-counts",
        "arm n original repeat both changes grades_changed",
        [
            [k, q["n"], q["original"], q["repeat"], q["both"], q["changes"], q["grades_changed"]]
            for k, q in sorted(counts.items())
        ],
    )


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(Path(sys.argv[2]))
    else:
        prepare(*map(Path, sys.argv[1:3]))
