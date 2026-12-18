"""Render the nineteen rows as ordinary Markdown, one sector at a time, in reading order."""

from pathlib import Path
import sys

from sentences import HERE
from materials import load


def table(folder):
    rows = load(folder / "placements.json")["sectors"]
    values = load(folder / "addresses.json")["tracks"]
    output = [
        "# Where each sign occurs",
        "",
        "Start at the first word of the outer band and move counterclockwise. Each table row is a single radial slice. C gives the [seven-band print](../geometry/circle/README.md). E gives the [eight-band drawing](https://bahai-library.com/bahaullah_daira_haykal) guided by [the transcription](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=6&lang=original). The two numbers add the letters of the invocation and the six names only. The last letter column in E gives the verse. There is no equivalent secure last track for C in this print.",
        "",
        "† flags especially difficult readings in E. All readings are normalized, including yá and alif. A dash in the second column means the position went into the shuffled test. The table gives features at the four places left out.",
        "",
        "| Place | Landmark | C invocation | C names | C sum | E invocation | E names | E sum | E verse | E name with article |",
        "|---:|---|---|---|---:|---|---|---:|---|---|",
    ]

    def tag(v, caution):
        return v + (" †" if caution else "")

    def line(*args):
        output.append("| " + " | ".join(map(str, args)) + " |")

    for j, r in enumerate(rows):
        assert j + 1 == r["sector"]
        a, b, _ = r["cambridge"]
        c, d, e = [tag(t, f) for t, f in zip(r["transcription"], r["guided_caution"])]
        feature = {
            2: "Triangle",
            3: "Triangle with centre stroke",
            "hooks": "Three hooks",
            None: "–",
        }[r["feature"]]
        line(
            j + 1,
            feature,
            a,
            b,
            values["seven"][j],
            c,
            d,
            values["eight"][j],
            e,
            tag(r["name"], r["name_caution"]),
        )
    output.extend(
        [
            "",
            "## The outer line of E",
            "",
            "The intervals refer to the space-separated tokens in normalized [BB00381 ¶5](https://portlandiator.github.io/PI_browser/?id=BB00381&paragraph=5&lang=original), starting at 1. The joined counts attach a separate و to the following word within a sector. The cuts are guided readings of the illustrations, not predicted locations.",
            "",
            "| Place | Word interval | Words | Joined | Letters | Abjad sum |",
            "|---:|---|---:|---:|---:|---:|",
        ]
    )
    begin = 1
    for r in rows:
        end = r["outer_end"]
        line(
            r["sector"],
            f"{begin}–{end}" if begin != end else begin,
            r["outer_words"],
            r["outer_joined"],
            r["letters"],
            r["sum"],
        )
        begin = end + 1
    output.extend(
        [
            "",
            "[What was measured](circles.md) · [Alternative values](numbers.md) · [Data](results/placements.json) · [Code](sectors.py)",
        ]
    )
    return "\n".join(output) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(table(HERE / "results"), end="")
    else:
        assert table(Path(sys.argv[1])) == (HERE / "sectors.md").read_text(
            encoding="utf8"
        )
