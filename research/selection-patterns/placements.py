"""Grade every equal-width third cut with other removals left in place."""

from collections import Counter, defaultdict
from pathlib import Path
import sys

from blind import pack, nums, results, string
from meaning import PROMPT, cases
from sample_texts import source_map, tag, table, write, vocab


def variants(pos):
    start = pos[0]
    inside = set(range(start + 38 + 5, start + 38 + 14))
    missing = sorted(inside - set(pos))
    width = len(missing)
    assert width > 0 and width == missing[-1] + 1 - missing[0]
    baseline = tuple(sorted(set(pos) | inside))
    for j in range(6, 16 - width):
        first = start + 38 + j - 1
        skip = tuple(range(first, first + width))
        current = tuple(i for i in baseline if i not in skip)
        assert len(current) == len(pos)
        yield j, skip, baseline, current


def run(raw, out, private):
    original = [
        (item, r)
        for stage, item, arm, r in cases(out)
        if stage in ("cutlong", "unitlong", "phaselong") and arm == "main"
    ]
    src = source_map(raw, {r["pin"] for _, r in original})
    _, a = vocab(raw)
    assert len(original) == 5 and len(src) == 5
    trials = []
    marks = {}
    for item, row in original:
        pin = row["pin"]
        before = nums(row["positions"])
        for start, skip, reference, current in variants(before):
            arm = f"p{start}"
            trials.append((pin, item, arm, pin, current))
            amount = sum(a[src[pin][1][i - 1]] for i in skip)
            marks[item, arm] = (start, len(skip), int(before == current), amount, reference)
    assert len(trials) == len(marks) == 32 and sum(k[2] for k in marks.values()) == 5
    pack(raw, out, private, "placement", trials, 5, src)
    batches = defaultdict(list)
    meta = []
    snippets = []
    tasks = []
    for row in table(out, "placement-key"):
        item = row["item"]
        arm = row["arm"]
        pin = row["pin"]
        j = int(row["pile"])
        txt = src[pin][2]
        start, width, chosen, amount, ref = marks[item, arm]
        primary = " ".join(txt[i - 1] for i in nums(row["positions"]))
        longer = " ".join(txt[i - 1] for i in ref)
        assert tag(primary) == row["sha256"]
        code = tag("relationship/" + row["id"])[:9]
        meta.append(
            [
                code,
                j,
                pin,
                item,
                arm,
                start,
                width,
                chosen,
                amount,
                row["id"],
                row["sha256"],
                string(ref),
                tag(longer),
            ]
        )
        snippets.append((code, primary, longer))
        batches[j].append(f"{code} A  {primary}\nB  {longer}\n")
    for j, pile in sorted(batches.items()):
        seq = sorted(pile, key=lambda v: tag(f"joint/{v}"))
        for panel in (1, 2):
            name = f"relations-{j:02}-{panel}"
            order = seq if panel == 1 else seq[::-1]
            body = PROMPT + "\n\n" + "\n".join(order)
            (private / (name + ".txt")).write_text(body, encoding="utf8")
            tasks.append([name, j, panel, len(seq), tag(body)])
    write(
        out,
        "relations-cases",
        "id pile pin item arm start width chosen amount standalone selected_sha256 comparison comparison_sha256",
        sorted(meta),
    )
    write(out, "relations-tasks", "name pile panel n sha256", tasks)
    write(private, "relations-local", "id shorter reference", snippets)


def report(out):
    cases = table(out, "relations-cases")
    tasks = table(out, "relations-tasks")
    sessions = {q["packet"]: q for q in table(out, "relations-sessions")}
    by_id = results(out, "placement")
    grades = table(out, "relations-grades")
    codes = {}
    for task in tasks:
        batch = [r for r in cases if r["pile"] == task["pile"]]
        assert len(batch) == len({r["pin"] for r in batch}) == int(task["n"])
        assert task["sha256"] == sessions[task["name"]]["prompt"]
        given = [r for r in grades if r["packet"] == task["name"]]
        assert len(given) == len(batch)
        assert {r["id"] for r in batch} == {r["id"] for r in given}
        for r in given:
            assert r["panel"] == task["panel"] and r["score"] in set("0123")
            codes[r["id"], r["panel"]] = int(r["score"])
    assert len(codes) == len(grades) == len(cases) * 2 and len(sessions) == len(tasks)
    counts = defaultdict(Counter)
    rows = []
    for r in sorted(cases, key=lambda q: (q["pin"], int(q["start"]))):
        lang = by_id[r["item"], r["arm"]]
        assert lang["id"] == r["standalone"]
        a, b = [codes[r["id"], str(n)] for n in (1, 2)]
        good = lang["pass"]
        new = int(a == b == 3)
        bucket = counts[r["pin"], r["chosen"]]
        bucket.update(dict(n=1, readable=good, relation=new, both=good * new))
        rows.append(
            [
                r[k]
                for k in ("pin", "item", "start", "width", "chosen", "amount", "standalone", "id")
            ]
            + [lang["left"], lang["right"], a, b, good * new]
        )
    write(
        out,
        "placements",
        "pin item third_start width chosen amount reading context a b class_a class_b both",
        rows,
    )
    write(
        out,
        "placement-counts",
        "pin chosen n readable relation both",
        [
            [p, k, c["n"], c["readable"], c["relation"], c["both"]]
            for (p, k), c in sorted(counts.items())
        ],
    )


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(Path(sys.argv[2]))
    else:
        run(*map(Path, sys.argv[1:4]))
