"""Pinned corpora. Coordinates are 1-based paragraph.normalized-token."""

import csv
import gzip
import io
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "order-clues"
sys.dont_write_bytecode = True
sys.path.insert(0, str(OLD))
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory as inv  # noqa: E402
import commentary  # noqa: E402

sys.path.insert(0, str(HERE))


def save(name, x):
    (HERE / name).write_text(
        json.dumps(x, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )


def table(name, fields, rows):
    dest = HERE / name
    handle = (
        io.StringIO(newline="")
        if name.endswith(".gz")
        else dest.open("w", encoding="utf8", newline="")
    )
    with handle as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(fields.split())
        out.writerows(sorted(rows))
        if name.endswith(".gz"):
            dest.write_bytes(gzip.compress(f.getvalue().encode("utf8"), mtime=0))


def scripture(path):
    # As in order-clues/circle_text.py (simple). Preserve the source file on disk.
    text = Path(path).read_text(encoding="utf8")
    lines = [x for x in text.splitlines() if x[:1].isdigit()]
    digest = sha256("\n".join(lines).encode()).hexdigest()
    assert len(lines) == 6236
    if digest == "244fef960ae27eb289ade46144d913041dc0944461a156ae18e471c0fe3a58d1":
        # Simple, including marks, gives exactly the pinned Simple Clean data
        # for this comparison. Nothing is redistributed or written to the input file.
        digest = sha256(re.sub("[ً-ْٰ]", "", "\n".join(lines)).encode()).hexdigest()
    assert digest == "7c74ab21103b99d8d0bacd94e7c11f5f5855b22d3f0d32e1f09fb6cd73764b58"
    for line in lines:
        c, v, s = line.split("|")
        yield c + "." + v, inv.normalize(s.replace("ۥ", "").replace("ۦ", "")).split()


def devotional(folder):
    # Identical paragraph rule to order-clues/balance_score.py
    manifest = json.loads((OLD / "prayer-sources.json").read_text(encoding="utf8"))
    for k, src in manifest.items():
        data = (folder / src["url"].rsplit("/", 1)[1]).read_bytes()
        assert sha256(data).hexdigest() == src["sha256"]
        raw = data.decode("utf8").split("#META#Header#End#", 1)[1]
        for n, paragraph in enumerate(re.split(r"(?m)^#+", raw), 1):
            if s := inv.normalize(paragraph):
                yield k, n, s


@dataclass
class Work:
    key: str
    w: list
    at: list

    @property
    def author(self):
        return self.key[:2]

    def loc(self, i):
        n, j = self.at[i]
        return f"{n}.{j}"

    def refs(self, places):
        return " ".join(self.loc(i) for i in places)


def pack(k, rows):
    w, at = [], []
    for n, s in rows:
        t = s.split()
        w.extend(t)
        at.extend((n, j) for j in range(1, len(t) + 1))
    return Work(k, w, at)


def works(collection, comparison=None):
    folder = Path(collection)
    for k, _, raw in inv.records(folder):
        yield pack(k, ((i, inv.normalize(s)) for i, s in enumerate(inv.paragraphs(raw), 1)))
    if comparison is not None:
        for source in (commentary.make(folder), devotional(Path(comparison))):
            for k, group in groupby(source, key=lambda x: x[0]):
                yield pack(k, ((n, s) for _, n, s in group))


def article(w):
    if w[:1] in ("و", "ف") and len(w) > 2:
        return w[1:]
    return w
