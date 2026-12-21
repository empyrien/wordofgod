"""Test initial letters, exact gloss choices and old alphabetic prayers."""

from initials import HERE, ORDERS, c, diff
from openings import save
from across import CHECK

HEADINGS = "فرد حي قيوم حكم عدل قدوس".split()


def checks(out):
    rows = c.read(HERE / "readings.csv")
    gloss = c.read(HERE / "glosses.csv")
    assert len(gloss) == 28
    assert [int(r["slot"]) for r in rows] == list(range(1, 31))
    assert [r["initial"] for r in rows] == list(ORDERS["hija30"])
    table = []
    matches = {}
    for field in ("pi", "only13", "preferred", "other"):
        words = [
            r["preferred"]
            if field == "only13" and i == 13
            else r["pi" if field == "only13" else field]
            for i, r in enumerate(rows, 1)
        ]
        base28 = words[:27] + words[-1:]
        base29 = words[:28] + words[-1:]
        matches[field] = dict(
            headings=[h for h in HEADINGS if h in words],
            comparison={
                k: diff({28: base28, 29: base29, 30: words}[len(o)], o)
                for k, o in CHECK.items()
            },
        )
        for school in ("sk082", "sk125"):
            matches[field][school] = [
                int(g["slot"])
                for g in gloss
                if words[int(g["slot"]) - 1] in g[school].split()
            ]
        matches[field]["either"] = sorted(
            set(matches[field]["sk082"] + matches[field]["sk125"])
        )
        if field != "only13":
            for g in gloss:
                x = int(g["slot"])
                name = words[x - 1]
                table.append(
                    dict(
                        reading=field,
                        slot=x,
                        word=name,
                        k82=int(name in g["sk082"].split()),
                        k125=int(name in g["sk125"].split()),
                    )
                )
    save(out / "comparisons.json", matches)
    c.write(out / "gloss-matches.csv", table)
    # Independent counts of the mim rank from the top of p.95 under the heading.
    # A boundary is an Arabic comma. The relevant formula is the third item on
    # p.96 l.10 (the previous line ends with ya).
    edges95 = [4, 9, 8, 8, 8, 6, 6, 7, 8, 7, 7, 8, 8, 8, 8, 8, 8]
    edges96 = [8, 8, 8, 8, 7, 7, 8, 7, 7]
    calls95 = [5, 8, 9, 8, 8, 6, 6, 7, 8, 7, 7, 8, 8, 8, 8, 8, 7]
    calls96 = [9, 8, 8, 8, 7, 7, 8, 6, 8]
    assert sum(edges95) == sum(calls95) == 126
    assert sum(edges96) + 3 == sum(calls96) + 2 == 71
    return matches


if __name__ == "__main__":
    for key, m in checks(HERE).items():
        print(
            key,
            m["headings"],
            m["comparison"]["hija30"],
            m["sk082"],
            m["sk125"],
            len(m["either"]),
        )
