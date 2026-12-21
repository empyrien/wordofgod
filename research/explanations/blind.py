"""Make two context packets and eight separate masked readings for each full opening."""

from collections import defaultdict
from random import Random
import sys
from targets import library
from collect import c, HERE, Path

sys.path.insert(0, str(HERE.parent / "paired-tens"))
from reading import source_spans, ARMS  # noqa: E402


def make(base, out, results=HERE):
    rng = Random(190225)
    selected = c.read(results / "selected.csv")
    starts = defaultdict(list)
    for r in c.read(results / "intervals.csv"):
        starts[r["pin"]].append(
            dict(
                section=r["p"],
                first=min(int(r["at_left"]), int(r["at_right"])),
                second=max(int(r["at_left"]), int(r["at_right"])),
            )
        )
    special = sorted(k for k, v in starts.items() if len(v) >= 4)
    wanted = set(special) | {r["pin"] for r in selected}
    source = defaultdict(dict)
    for k, p, w in library(base):
        if k in wanted:
            source[k][str(p)] = w
    out.mkdir(exist_ok=True, parents=True)
    (out / "later.md").write_bytes((HERE / "later.md").read_bytes())
    (out / "stream.md").write_bytes((HERE / "stream.md").read_bytes())
    record = []
    for letter in ("P", "Q"):
        rows = []
        for num, idx in enumerate(rng.sample(range(len(selected)), len(selected)), 1):
            r = selected[idx]
            k = r["pin"]
            w = source[k][r["p"]].copy()
            i, j = sorted([int(r["at_left"]) - 1, int(r["at_right"]) - 1])
            w[i] = "[" + w[i] + "]"
            w[j] = "[" + w[j] + "]"
            label = letter + str(num)
            rows.append(label + "  " + " ".join(w[max(0, i - 22) : j + 23]))
            record.append(dict(label=label, source=idx + 1))
        (out / (letter + ".txt")).write_text("\n".join(rows) + "\n", encoding="utf-8")
    c.write(out / "context-key.csv", record)
    spans = {k: source_spans(k, starts[k], source[k]) for k in special}
    record = []
    for g in range(2):
        versions = {k: rng.sample(ARMS, 4) for k in special}
        for a in range(4):
            label = f"S{g * 4 + a + 1}"
            lines = []
            for j, k in enumerate(rng.sample(special, len(special)), 1):
                arm = versions[k][a]
                coords = spans[k][arm][:4]
                words = [w for p, s, t in coords for w in source[k][p][s - 1 : t]]
                assert len(words) == 8
                item = f"{label}-{j}"
                lines.append(item + "  " + " ".join(words))
                record.append(
                    dict(
                        label=item,
                        pin=k,
                        arm=arm,
                        spans=" ".join(f"{p}.{s}-{t}" for p, s, t in coords),
                    )
                )
            (out / (label + ".txt")).write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )
    c.write(out / "stream-key.csv", record)


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))
