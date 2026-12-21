"""Read the complete pinned BB and BH panels with explicit historical group labels."""

import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory as inv  # noqa: E402


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, records, fields=None):
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=fields or list(records[0]), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(records)


GROUPS = {r["pin"]: r for r in read(HERE.parent / "text-families/components.csv")}


def readings(base, prefix="", sample="all"):
    """Return (catalogue id, conservative split label, original paragraphs).

    Default to every available record. A group is for split isolation, not
    authorship or proof of parallelism. Never use the group prefix for authorship.
    """
    if sample not in ("all", "main", "omitted"):
        raise ValueError(sample)
    for pin, _, raw in inv.records(base, prefix):
        label = GROUPS[pin]["main"]
        if sample == "all" or (pin == label) == (sample == "main"):
            yield pin, label, list(enumerate(inv.paragraphs(raw), 1))


def assert_separate(earlier, later):
    """A held-out check must not cross a known group, including across authors."""
    a, b = ({GROUPS[k]["main"] for k in keys} for keys in (earlier, later))
    if a & b:
        raise ValueError("Shared groups: " + ", ".join(sorted(a & b)))
    return True
