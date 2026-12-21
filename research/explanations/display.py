"""Use exactly the stored positions to restore the written forms without adding material."""

from random import Random
from pathlib import Path
import sys
from collect import HERE, c
from original import forms


def main(base, out):
    out.mkdir(exist_ok=True, parents=True)
    rows = c.read(HERE / "stream-key.csv")
    keys = {r["pin"] for r in rows}
    passages = {
        k: c.inv.paragraphs(raw) for k, _, raw in c.inv.records(base, "BH") if k in keys
    }
    rng = Random(103286)
    rng.shuffle(rows)
    assignments = []
    for i, r in enumerate(rows, 1):
        tokens = []
        k = r["pin"]
        for span in r["spans"].split():
            p, limits = span.split(".")
            a, b = map(int, limits.split("-"))
            tokens.extend(forms(passages[k][int(p) - 1])[a - 1 : b])
        assert len(tokens) == 8
        label = f"D{i}"
        (out / (label + ".txt")).write_text(
            label + "  " + " ".join(tokens) + "\n", encoding="utf8"
        )
        assignments.append(
            dict(second=label, first=r["label"], rendered=" ".join(tokens))
        )
    c.write(out / "display-key.csv", assignments)
    note = "The sources are historical. Use their own orthographic conventions. A written carrier of hamza can be insensitive to case. Treat the spelling as transmitted and decide the grammatical role by context.\n\n"
    (out / "instructions.md").write_text(
        note + (HERE / "stream.md").read_text(), encoding="utf8"
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
