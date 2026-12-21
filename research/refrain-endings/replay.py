"""Replay two independent readings of PR23 with the nine boundary locations fixed."""

import json
from pathlib import Path
import sys

from choose import HERE, c, digest
from prepare import render, tokens

WORK = "BH00648"


def pair_string(words):
    return render([{"token": x} for x in words])


def windows():
    rows = c.read(HERE / "windows.csv")
    assert [int(r["anchor"]) for r in rows] == list(range(2, 10))
    out = {}
    for lab in ("A", "B"):
        for split in (False, True):
            windows = []
            for row in rows:
                text = row[lab]
                assert len(text.split()) == 6
                if split:
                    text = text.replace("لانهایات", "لا نهایات")
                words = tokens(text.encode())[0]
                assert len(words) >= 3
                windows.append(words[-3:])
            out[lab + ("-split" if split else "")] = windows
    return out


def make(folder):
    full = json.loads((folder / "full.json").read_text())
    pi = full[WORK]
    near = [x["token"] for x in pi["near"]]
    end = [x["token"] for x in pi["end"]]
    assert end[::2] == near[1::2]
    original = [near[i : i + 2] + [end[i + 1]] for i in range(0, 16, 2)]
    addition = [row[:] for row in original]
    addition[1] = addition[1][1:] + ["لانهايات"]
    addition[6] = [addition[6][1], "لانهايات", addition[6][2]]
    variants = {"PI": original, "PI-plus-two": addition, **windows()}
    labels = {}
    table = []
    for name, rows in variants.items():
        for arm, i in (("end", 1), ("near", 0)):
            words = [w for row in rows for w in row[i : i + 2]]
            pair = pair_string(words)
            baseline = end if i else near
            different = [
                str(k + 1)
                for k, (x, y) in enumerate(zip(baseline, words, strict=True))
                if x != y
            ]
            if name in ("A", "B"):
                labels.setdefault(pair, []).append(name + "-" + arm)
            table.append(
                dict(
                    witness=name,
                    arm=arm,
                    changes=len(different),
                    positions=" ".join(different),
                    text=pair,
                )
            )
    assert len(labels) == 3
    c.write(folder / "replays.csv", table)
    controls = []
    for real in (True, False):
        eligible = {
            r["pin"]
            for r in c.read(HERE / "results.csv")
            if (r["version"] == "plain") == real
            and r["language"] == "Per"
            and r["pin"] != WORK
        }
        for i, k in enumerate(
            sorted(eligible, key=lambda s: digest("check23/" + s))[:4]
        ):
            arm = "plain" if real else ("near", "end", "mixed", "end")[i]
            controls.append((k, arm, render(full[k][arm])))
    assert len(controls) == 8
    keys = []
    for j, (text, variations) in enumerate(labels.items()):
        for panel in range(2):
            r = "V" + str(1 + j + 3 * panel)
            packet = []
            for pin, arm, body in controls + [(WORK, "+".join(variations), text)]:
                key = digest("PR23/" + r + "/" + pin)[:10]
                assert len(body.replace(" · ", " ").split()) == 16
                packet.append(dict(case=key, text=body))
                keys.append(
                    dict(case=key, reader=r, pin=pin, arm=arm, digest=digest(body))
                )
            c.write(folder / (r + ".csv"), sorted(packet, key=lambda row: row["case"]))
    assert len(keys) == len({row["case"] for row in keys}) == 54
    c.write(folder / "replay-key.csv", keys)


if __name__ == "__main__":
    make(Path(sys.argv[1]))
