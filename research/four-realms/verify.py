"""Recompute all published tables, then compare to three separate implementations."""

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def rows(file):
    with file.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def compare(name, primary, second):
    if len(primary) != len(second) or sorted(primary) != sorted(second):
        a, b = set(primary), set(second)
        raise ValueError(
            (name, len(primary), len(second), list(a - b)[:1], list(b - a)[:1])
        )
    print(name, len(primary), "identical")


def check_windows(out, alt):
    for key, flag, accepted in [
        ("all-windows", "discovery", "0"),
        ("first", "primary", "1"),
    ]:
        a = [
            (
                r["pin"],
                int(r["paragraph"]),
                r["order"],
                r["positions"],
                r["images"],
                r["image_positions"],
                r["following"],
            )
            for r in rows(out / "windows.csv")
            if r[flag] == accepted
        ]

        def get(r, label):
            return " ".join(str(s[label] or "-") for s in r["slots"])

        b = [
            (
                r["pin"],
                r["paragraph"],
                " ".join(r["order"]),
                get(r, "position"),
                get(r, "image"),
                get(r, "image_position"),
                get(r, "following"),
            )
            for r in read(alt / (key + ".json"))
        ]
        compare(key, a, b)


def check_starts(out, alt):
    a = [
        (
            r["pin"],
            int(r["paragraph"]),
            int(r["start"]),
            int(r["second"]),
            r["kind"],
            r["bits"],
            r["left_bits"],
            r["rightward_bits"],
            r["scan_words"],
            r["scan"],
            r["main"],
        )
        for r in rows(out / "forward.csv")
        if r["set"] in ("BB", "BH")
    ]

    def mask(r, which):
        n = 5 if r["type"] == "MJ" else 2
        return "".join(str(int(t)) for t in r[which][:n])

    b = []
    for line in (alt / "starts.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        b.append(
            (
                r["pin"],
                r["paragraph"],
                r["first"],
                r["second"],
                r["type"][0],
                mask(r, "exact"),
                mask(r, "earlier"),
                mask(r, "later"),
                " ".join(r["scan_nouns"]),
                str(int(all(r["scan"]))),
                str(int(r["family_representative"])),
            )
        )
    compare("two-noun starts", a, b)


def check_values(out, alt):
    a = [
        (
            r["pin"],
            r["paragraph"],
            r["start"],
            r["scope"],
            r["word"],
            r["expected"],
            r["answer"],
        )
        for r in rows(out / "rubies.csv")
    ]
    b = [
        (
            r["pin"],
            r["paragraph"],
            r["position"],
            {"same frame": "frame", "ending only": "ending"}[r["pattern"]],
            r["start"],
            r["target"],
            r["actual"],
        )
        for r in rows(alt / "specific.csv")
    ]
    compare("directions and scopes", a, b)
    for first, suffix in [(False, ""), (True, "-first")]:
        a = [
            (
                r["pin"],
                r["paragraph"],
                r["start"],
                r["word"],
                r["predicted"],
                r["frequent"],
                r["answer"],
            )
            for r in rows(out / "transfer.csv")
            if not first or r["first"] == "1"
        ]
        b = [
            (
                r["pin"],
                r["paragraph"],
                r["position"],
                r["start"],
                r["numeric"],
                r["frequency"],
                r["actual"],
            )
            for r in rows(alt / ("transfer" + suffix + ".csv"))
        ]
        compare("transfer" + suffix, a, b)


def main(base, update, library):
    def run(name, *args):
        subprocess.run(
            [sys.executable, "-B", HERE / (name + ".py"), *args],
            check=True,
            stdout=subprocess.DEVNULL,
        )

    with TemporaryDirectory() as folder:
        root = Path(folder)
        out = root / "primary"
        out.mkdir()
        for name in ("realms", "spacing", "forward", "equal", "opportunities"):
            extra = (update, library) if name == "forward" else ()
            run(name, base, *extra, out)
        expected = {p.name for p in HERE.iterdir() if p.suffix in (".json", ".csv")}
        actual = {p.name for p in out.iterdir()}
        if actual != expected:
            raise ValueError(actual ^ expected)
        for file in sorted(actual):
            if (out / file).read_bytes() != (HERE / file).read_bytes():
                raise ValueError("output differs: " + file)
        print(len(actual), "exact table and summary files")
        for name, check in [
            ("recount", check_windows),
            ("alternate", check_starts),
            ("alternate_values", check_values),
        ]:
            run(name, base, root / name)
            check(out, root / name)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: verify.py COLLECTION UPDATE LIBRARY")
    main(*map(Path, sys.argv[1:]))
