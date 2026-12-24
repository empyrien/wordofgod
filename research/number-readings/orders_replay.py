"""Replay the five-term comparison and reverse lookup in a temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse

from after import HERE, GROUPS, ab, load, listnums, phrase, h
from after_replay import check
from land_replay import copy_replies
from lists import texts
import orders
import orders_read
import restart
import audit_restart


def show(raw, order=None):
    w = texts(raw)["fa1"]
    if order is not None:
        choices = [r for r in load(HERE/"orders-open/orders.csv") if r["order"] == order]
        if not choices:
            raise ValueError("Expected a permutation of 12345")
        choice = choices[0]
        p = listnums(choice["positions"])
        assert h(phrase(w, p)) == choice["nine"] and h(phrase(w, p[2:])) == choice["seven"]
        print("Order", order, "steps", choice["steps"])
        print("Positions", choice["positions"])
        print("Nine", phrase(w, p))
        print("Seven", phrase(w, p[2:]))
        return
    for row in load(HERE/"restart-results/sites.csv"):
        print(row["source"], "first internal gap", row["index"], "case", row["case"])
        a, b, c = (listnums(row[k]) for k in ("lead", "positions", "follow"))
        assert h(phrase(w, a+b+c)) == row["digest"]
        for label, indices in (("Before", a), ("Selected", b), ("Next", c)):
            print(label, *indices)
            print(phrase(w, indices))


def verify(raw, volumes, collection):
    # The two implementations take their family and letter assignments from different modules.
    families = {r["pin"]:r["main"] for r in load(HERE.parent/"text-families/components.csv")}
    with (raw/"records.tsv").open(encoding="utf8") as fh:
        actual = dict(line.split(None, 2)[:2] for line in fh if line.startswith(("BB", "BH")))
    assert len(actual) == 12312 and actual == families == {k:v["main"] for k,v in GROUPS.items()}
    assert [k for k, v in actual.items() if v == restart.PIN] == [restart.PIN]
    assert len(ab) == 37 and ab == audit_restart.TABLE
    print("Both tables agree on all 12,312 record assignments and 37 letter values.")
    with TemporaryDirectory(prefix="writings-orders-") as td:
        root = Path(td)
        orders.generate(raw, root/"orders-open", root/"cards")
        orders.overlap(raw, root/"orders-overlap")
        orders_read.score(root/"orders-open", root/"orders-review")
        orders_read.grammar(raw, root/"orders-review", root/"orders-grammar", root/"asks")
        copy_replies("orders-grammar", root)
        restart.run(raw, volumes, root/"restart-results")
        audit_restart.run(collection, root/"restart-audit.csv")
        check(root/"restart-audit.csv", root/"restart-results/expected.csv")
        check(HERE/"restart-audit.csv", root/"restart-audit.csv")
        count = 1
        for folder in ("orders-open", "orders-overlap", "orders-review", "orders-grammar", "restart-results"):
            a, b = HERE/folder, root/folder
            expected = {p.relative_to(a) for p in a.rglob("*") if p.is_file()}
            assert expected == {p.relative_to(b) for p in b.rglob("*") if p.is_file()}
            for name in expected:
                check(a/name, b/name)
            count += len(expected)
        print(count, "files verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--order", help="Five digits in any order, for example 21345")
    mode.add_argument("--sites", action="store_true", help="Show the words before, at and after each match")
    mode.add_argument("--verify", nargs=2, type=Path, metavar=("VOLUMES", "COLLECTION"))
    a = parser.parse_args()
    if a.verify:
        verify(a.raw, *a.verify)
    else:
        show(a.raw, a.order)
