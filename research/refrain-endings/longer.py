"""Build continuation packets under the fixed rules, skipping when there are no eligible targets."""

from pathlib import Path
import json
import sys

from agree import items, both, joint_code
from prepare import render
from choose import digest, c


def make(folder):
    data = items()
    selected = {pin for (pin, arm), pair in data.items() if arm == "end" and both(pair)}
    print("Jointly readable targets before adjudication", len(selected))
    if not selected:
        return
    streams = json.loads((folder / "full.json").read_bytes())
    packets = []
    record = []
    for (pin, arm), pair in data.items():
        if pin not in selected and arm != "plain":
            continue
        z = streams[pin][arm]
        assert (
            digest(render(z[8:]))
            == pair[1][0]["tail_digest"]
            == pair[2][0]["tail_digest"]
        )
        code = digest("long21/" + joint_code(pair))[:12]
        packets.append(dict(case=code, text=render(z)))
        record.append(
            dict(
                case=code,
                previous=joint_code(pair),
                pin=pin,
                arm=arm,
                locations=" ".join(x["source"] for x in z),
                derived=render(z) if arm != "plain" else "",
            )
        )
    c.write(folder / "long-key.csv", sorted(record, key=lambda x: x["case"]))
    for label in ("T1", "T2"):
        c.write(
            folder / (label + ".csv"),
            sorted(packets, key=lambda x: digest(label + "/" + x["case"])),
        )
    print(len(packets), "masked continuations")


if __name__ == "__main__":
    make(Path(sys.argv[1]))
