"""Make the second independent packet only after scoring the first."""

from pathlib import Path
import json
import sys
from bridge import ROLES, digest, write, records, load, locs


def main(original, folder, raw):
    picks = json.loads((folder / "bridge-selection.json").read_text())["sample"]
    runs = load(folder / "bridge-ledger.json.gz")["runs"]
    roles = {20: 0, 16: 1}
    other = sorted(
        set(range(1, 25)) - set(roles), key=lambda n: digest("extend-role/" + str(n))
    )
    roles.update(zip(other, [0] * 5 + [1] * 5 + [2] * 6 + [3] * 6))
    text = records(original)
    lines = []
    labels = {}
    initial = json.loads((folder / "bridge-packets.json").read_text())["labels"]
    for n, pick in enumerate(picks, 1):
        linked, _, control, ordinary = locs(runs, pick)
        mixed = [
            linked[j - 1 + offset]
            for offset in (0, 8)
            for j in (3, 1, 4, 2, 7, 5, 8, 6)
        ]
        i = roles[n]
        coords = [linked, mixed, control, ordinary][i]
        before = next(
            r for r in initial.values() if r["number"] == n and r["role"] == ROLES[i]
        )
        assert coords[:8] == before["words"]
        s = " ".join(text[k][j - 1] for k, j in coords)
        assert len(s.split()) == 16
        uid = digest("cont-1/" + str(n))[:10]
        lines.append(uid + "\t" + s)
        labels[uid] = dict(number=n, role=ROLES[i], words=coords, digest=digest(s))
    doc = "\n".join(sorted(lines, key=lambda s: digest("sort-2/" + s[:10]))) + "\n"
    (raw / "continuation.tsv").write_text(doc, encoding="utf8")
    write(dict(labels=labels, sha256=digest(doc)), folder / "bridge-extension.json")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
