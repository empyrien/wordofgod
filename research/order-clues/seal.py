"""Publish all primary calls and commit the exact bytes of every diagnostic too."""

from pathlib import Path
from hashlib import sha256
import json, sys


def seal(path):
    b = Path(path).read_bytes()
    data = json.loads(b.decode())
    return {
        "complete_sha256": sha256(b).hexdigest(),
        "primary": data["tests"]["new2"],
        "training_table_sha256": data["table_sha256"],
        "dictionary": data["dictionary"],
        "all_counts": {k: len(v["calls"]) for k, v in data["tests"].items()},
    }


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(seal(sys.argv[1]), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
    )
