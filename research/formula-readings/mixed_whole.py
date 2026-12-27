"""Compare whole readings, one copy in source order and one shuffled by pieces."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from random import Random

from numeral_advice import write


def pairs(whole):
    index = []
    packets = {}
    for c in ("d", "g", "b"):
        spans = whole[c]
        for i in range(1, 4):
            tag = f"pair_{c}_{i}"
            rng = Random("whole-address-28." + tag)
            true = list(range(len(spans)))
            other = rng.sample(true, len(true))
            ordered = ((i - 1) + "dgb".index(c)) % 2  # alternate sides within each triplet
            p = (true, other) if not ordered else (other, true)
            text = "\n\n".join(
                label + "\n" + "\n".join(spans[j] for j in seq) for label, seq in zip("AB", p)
            )
            index.append(
                [
                    tag,
                    c,
                    i,
                    len(spans),
                    "AB"[ordered],
                    " ".join(str(j + 1) for j in other),
                    sha256(text.encode()).hexdigest(),
                ]
            )
            packets[tag] = text
    return index, packets


if __name__ == "__main__":
    out, d = map(Path, sys.argv[1:])
    index, packets = pairs(json.loads((d / "mixed-complete.json").read_text()))
    write(out, "mixed-pairs", "packet source reader size true other packet_sha256", index)
    (d / "paired-whole.json").write_text(json.dumps(packets, ensure_ascii=False) + "\n")
