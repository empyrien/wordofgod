"""Replay the blinded packet inputs, scores and other analyses. Model judgments are data."""

import sys, tempfile, subprocess
from hashlib import sha256
from pathlib import Path
from read_ratings import recompute, describe
from read_screen import load
from read_streams import Book, windows, part
from collections import Counter, defaultdict
from read_joins import make, ROW

HERE = Path(__file__).resolve().parent


def run(script, args):
    subprocess.run(
        [sys.executable, str(HERE / (script + ".py")), *map(str, args)], check=True, cwd=HERE
    )


def check_records():
    # Use a toy Persian or Arabic grammar independently of corpus words.
    lines = [(1, "x a y x b y x c y x d y x e y x f y x g y".split())]
    b = Book("toy", lines)
    t = [r for _, r in windows(b, defaultdict(Counter)) if r.rule == "between"]
    assert len(t) == 1 and b.take(t[0].idx) == tuple("abcdefg") and not t[0].next
    b = Book("two", [(1, "p q a b c d e p q f g h i j p q k l m n o p q".split())])
    assert any(
        r.rule == "three" and b.take(r.idx) == tuple("aecfjhkom")
        for _, r in windows(b, defaultdict(Counter))
    )
    assert part("BB00024") == "explore" and part("BB00011") == "repeat"
    assert make(ROW) == (1221, 1225, 1223, 1228, 1232, 1230, 1235, 1239, 1237)
    for name in ("read-ratings", "read-repeat-ratings"):
        r = load(HERE / (name + ".json"))
        recompute(r)
        distinct = {}
        for item in r["rows"]:
            distinct.setdefault((item["kind"], item["sequence"]), item)
        assert describe(list(distinct.values())) == r["unique_by_kind"]


def replay(root, paths, simple):
    def check(script, args, name):
        src = HERE / name
        dest = root / name
        run(script, [*args, dest])
        if dest.read_bytes() != src.read_bytes():
            raise ValueError(f"mismatch {name}: {sha256(dest.read_bytes()).hexdigest()}")
        print("match", name)

    check("read_streams", [*paths, "explore"], "read-counts.json")
    for phase, name, sub in (("explore", "read-", "one"), ("repeat", "read-repeat-", "two")):
        sk = "read-scores.json" if sub == "one" else "read-repeat.json"
        check("read_screen", [*paths, phase], sk)
        d = root / sub
        check(
            "read_packet",
            [*paths, root / sk, phase, root / "read-scores.json", d],
            name + "packet.json",
        )
        rec = load(HERE / (name + "ratings.json"))
        ref = {r["uid"]: r for r in rec["rows"]}
        for row in load(d / "key.json"):
            assert all(ref[row["uid"]][k] == v for k, v in row.items() if k != "text")
    check("read_joins", [*paths, simple, root / "three"], "read-joins.json")
    ref = {r["uid"]: r for r in load(HERE / "read-grammar.json")["rows"]}
    for row in load(root / "three" / "key.json"):
        assert all(ref[row["uid"]][k] == v for k, v in row.items())
    print("matched selection keys and recomputed descriptive ratings")


if __name__ == "__main__":
    check_records()
    if len(sys.argv) > 1:
        with tempfile.TemporaryDirectory() as tmp:
            replay(
                Path(tmp), [Path(a).resolve() for a in sys.argv[1:3]], Path(sys.argv[3]).resolve()
            )
