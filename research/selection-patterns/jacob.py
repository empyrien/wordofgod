"""Replay one abjad selection with both divisions of the text, retaining the exact exterior words."""

from pathlib import Path
import sys

from audit_positions import normalize
from blind import CHALLENGE, string
from edits import expand, pairs
from patterns import words
from sample_texts import table, tag, write, source_map

# Bahá'í Reference Library. First 107 space-separated forms after the address to Moses (inclusive).
SOURCE = "https://www.bahai.org/r/998154401"
READING = "b771c6f0a2dd38f4d927f145667430430975b955345264fd5c66bc272eb6b369"
VARIANTS = {
    13: "الاسمآء",
    17: "عُرفتُ",
    20: "الاقدام",
    23: "بهآئی",
    25: "اُعرف",
    28: "الاعهاد",
    30: "ظهرتُ",
    40: "کلّشئ",
    44: "یَهْوَهْ",
    102: "کبریآئی",
}


def readings(forms):
    printed = [VARIANTS.get(i, forms[i - 1 + int(i > 40)]) for i in range(1, 108)]
    assert tag(" ".join(printed)) == READING
    assert (
        tag(normalize(" ".join(printed)))
        == "2bd981a918507411770bcab32a5677eba74221162a02bd6420a5a92442721bfb"
    )
    return [("inventory", forms[:107]), ("library", printed)]


def run(raw, out, private):
    case = next(r for r in table(out, "rearranged-starts") if r["item"] == "R05-03")
    data = source_map(raw, {case["pin"], case["bb"]})
    edges, _, target = data[case["pin"]]
    start = edges[8]
    assert start == 613 and edges[9] - start == 160
    borders, source, _ = data[case["bb"]]
    first = int(case["first"]) - 1
    assert first == borders[413] + 21 and first + 11 <= borders[414]
    measure = words(raw)
    spec = tuple(measure[t] for t in source[first : first + 11])
    assert spec[:5] == pairs(case["pattern"])
    labels = {5: "rearranged", 8: "carriedshort", 11: "carriedlong"}
    cards = []
    rows = []
    tasks = []
    for version, forms in readings(target[start : edges[9]]):
        for steps, stage in labels.items():
            selected = expand(spec[:steps])
            assert (len(selected), selected[-1]) == {5: (24, 51), 8: (42, 84), 11: (54, 107)}[steps]
            for arm, indices in (
                ("main", selected),
                ("prose", tuple(range(selected[0], selected[0] + len(selected)))),
            ):
                code = tag(f"collation/{version}/{steps}/{arm}")[:9]
                text = " ".join(forms[i - 1] for i in indices)
                if arm == "main" and version == "inventory":
                    ref = next(
                        q
                        for q in table(out, stage + "-key")
                        if q["item"] == "R05-03" and q["arm"] == "main"
                    )
                    assert (
                        tag(text) == ref["sha256"]
                        and string(x + start for x in indices) == ref["positions"]
                    )
                cards.append([code, version, steps, arm, string(indices), text])
    masked = []
    for k, (code, version, steps, arm, pos, text) in enumerate(sorted(cards), 1):
        rows.append([code, k, version, steps, arm, pos, tag(text)])
        masked.append([code, text])
        body = CHALLENGE + "\n" + code + " " + text + "\n"
        for panel in (1, 2):
            name = f"collation-{k:02}-{panel}"
            (private / (name + ".txt")).write_text(body, encoding="utf8")
            tasks.append([name, k, panel, 1, tag(body)])
    write(out, "collation-cases", "id pile version steps arm positions sha256", rows)
    write(out, "collation-tasks", "name pile panel rows sha256", tasks)
    write(private, "collation-local", "id text", masked)


def report(out):
    sessions = {r["packet"]: r for r in table(out, "collation-sessions")}
    tasks = {r["name"]: r for r in table(out, "collation-tasks")}
    grades = table(out, "collation-grades")
    cards = table(out, "collation-cases")
    assert len(sessions) == len(tasks) == len(grades) == len(cards) * 2 == 24
    index = {r["id"]: r for r in cards}
    scores = {}
    for r in grades:
        n = r["packet"]
        req = tasks[n]
        assert req["sha256"] == sessions[n]["prompt"]
        assert req["panel"] == r["panel"] and req["pile"] == index[r["id"]]["pile"]
        scores[r["id"], r["panel"]] = int(r["score"])
    assert len(scores) == 24
    rows = []
    for n, row in index.items():
        a, b = [scores[n, p] for p in ("1", "2")]
        rows.append([int(row["steps"]), row["arm"], row["version"], n, a, b, int(a == b == 3)])
    write(out, "collation-review", "steps arm version id first second joint", sorted(rows))


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(Path(sys.argv[2]))
    else:
        run(*map(Path, sys.argv[1:4]))
