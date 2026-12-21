"""Make independent anonymous sheets for the first and follow-up prayer joins."""

from materials import load, save, documents
from prayers import whole
from language import packet
from grade import pages
from pathlib import Path
import sys


def additional(D, work):
    data = load("prayers-graphs.json.gz")
    primary = load("prayers.json")
    seen = set()
    for part in ("explore", "reserve"):
        for label, x, y, points in primary[part + "/completed"]["cases"]:
            seen.add((x, y))
    extra = []
    for part in ("reserve", "all"):
        for lab, item in data[part + "/completed"].items():
            group = [r[0] for r in item["records"]]
            for i, j, a, b in item["edges"]:
                if a > b and [i, j] in item["abjad"]["forced"]:
                    x, y = group[i], group[j]
                    if (x, y) not in seen:
                        extra.extend(
                            whole(
                                D,
                                "unequal/" + part + "/" + lab + "/" + x + "/" + y,
                                x,
                                y,
                                group,
                            )
                        )
                        seen.add((x, y))
    for lab, item in data["reserve/completed"].items():
        group = [r[0] for r in item["records"]]
        for path in item["abjad"]["paths"]:
            if len(path) != 5:
                continue
            for i, j in zip(path, path[1:]):
                x, y = group[i], group[j]
                if (x, y) in seen:
                    continue
                extra.extend(whole(D, "five/" + lab + "/" + x + "/" + y, x, y, group))
                seen.add((x, y))
    res = packet(work, "extra", extra, 193663)
    save("prayer-sheets.json", res)
    pages(Path(work), ["joins", "extra"], "bound")
    print(len(seen), len(extra))


if __name__ == "__main__":
    additional(documents(*sys.argv[1:3]), sys.argv[3])
