"""Check continuation IDs and create an anonymous packet without the key or repetition flags."""

from pathlib import Path
import sys
from choose import HERE, c, digest


def index(path):
    rows = c.read(path)
    d = {r["case"]: r for r in rows}
    assert len(d) == len(rows)
    return d


def collect(folder):
    readers = {}
    packets = {}
    for r in ("T1", "T2"):
        packets[r] = index(folder / (r + ".csv"))
        readers[r] = index(HERE / "votes" / (r + ".csv"))
        assert set(packets[r]) == set(readers[r])
        for v in readers[r].values():
            assert v["complete"] in ("yes", "no") and v["repeated"] in ("yes", "no")
            assert None not in v and v["rest"] and v["bridge"]
            assert v["gloss"] or v["complete"] == "no"
    assert packets["T1"] == packets["T2"]
    return packets["T1"], readers["T1"], readers["T2"]


def explanation(v):
    return " / ".join(v[key] for key in ("gloss", "bridge", "rest"))


def build(folder):
    packet, a, b = collect(folder)
    rows = [
        dict(case=k, text=item["text"], A=explanation(a[k]), B=explanation(b[k]))
        for k, item in packet.items()
        if a[k]["complete"] == b[k]["complete"] == "yes"
    ]
    c.write(
        folder / "assessment16.csv",
        sorted(rows, key=lambda row: digest("review16/" + row["case"])),
    )
    print(len(rows), "jointly positive continuations")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
