from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from junction import CANDIDATE, HERE, run, join_waw, c

assert join_waw("قَدْرَ حَرفَین و کیف فوق ذلک و قد نزّلنا فی مبادی الاختلافات") == CANDIDATE
assert join_waw("کیف و فوق") == "كيف وفوق"
with TemporaryDirectory() as name:
    folder = Path(name)
    hits, scores = run(Path(sys.argv[1]), folder)
    assert {x.name for x in folder.iterdir()} == {
        "agreements.csv",
        "counts.json",
        "hits.csv",
    }
    for x in folder.iterdir():
        assert (HERE / x.name).read_bytes() == x.read_bytes(), x.name
    assert [
        (r["record"], r["paragraph"]) for r in hits if r["phrase"] == CANDIDATE
    ] == [("BB00108", 40)]
    assert [s["score"] for s in scores] == [
        "0",
        "10",
        "10",
        "10",
        "10",
        "8",
        "8",
        "9",
        "",
        "9",
        "9",
        "",
    ]
    for s, r in zip(scores, c.read(HERE / "readings.csv"), strict=True):
        if s["score"] and s["score"] != "0":
            assert int(s["score"]) == sum(
                a == b
                for a, b in zip(
                    join_waw(r["reading"]).split(), CANDIDATE.split(), strict=True
                )
            )
    print(
        "Both panels checked. The readings are hand collations, not machine readings of the pages."
    )
