"""Reconcile the two cited sizes of the comparison panel without reading the reserve."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import tarfile

from corpus import inventory
from commentary import ab_catalog

# Same treatment of digit runs as third-word/passages.py and orders-of-being.
DIGITS = re.compile(r"\d+(?:[٬,]\d{3})?")


def check(collection, run):
    rows = ab_catalog(collection)
    seen, tokens, digits = set(), Counter(), Counter()
    for name, expected in inventory.SNAPSHOT["sha256"].items():
        if not name.startswith("original-"):
            continue
        path = collection / name
        assert sha256(path.read_bytes()).hexdigest() == expected
        with tarfile.open(path, "r:") as archive:
            for item in archive:
                label = PurePosixPath(item.name).name.removesuffix(".txt")
                if label not in rows or not item.isfile():
                    continue
                assert label not in seen
                seen.add(label)
                for para in inventory.paragraphs(archive.extractfile(item).read()):
                    tokens[label] += len(inventory.normalize(para).split())
                    digits[label] += len(DIGITS.findall(para))
    panel = run / "panels/comparison"
    stored = {r[0] for r in json.loads((panel / "records.json").read_text())}
    counts = json.loads((panel / "counts.json").read_text())["all"]
    assert stored == {k for k in seen if tokens[k]}
    assert counts["normalized_words"] == sum(tokens.values())
    print(json.dumps(dict(present=len(seen), used=len(stored), without_letters=sorted(seen - stored),
                          words=sum(tokens.values()), numbers=sum(digits.values()),
                          words_and_numbers=sum(tokens.values()) + sum(digits.values()),
                          kept=counts["words"]), sort_keys=True, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("run", type=Path)
    args = p.parse_args()
    check(args.collection, args.run)
