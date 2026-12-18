"""Copy verified public sources into a local staging directory only on request."""

import argparse
from pathlib import Path
import hashlib
import subprocess
from edition_sources import SOURCES, INBA49_TXT

OFFICIAL = (
    "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml",
    "238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7",
)


def check(data, digest, name):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(
            f"Different edition for {name}. Use the pinned copy or record a fresh test."
        )


def stage(folder, editions, download):
    todo = {"brl.xhtml": OFFICIAL}
    if editions:
        todo.update({"editions/" + key: source for key, source in SOURCES.items()})
    for name, (url, digest) in todo.items():
        path = folder / name
        if not path.exists() and download:
            data = subprocess.check_output(
                [
                    "curl",
                    "--fail",
                    "--silent",
                    "--show-error",
                    "--location",
                    "--proto",
                    "=https",
                    "--retry",
                    "2",
                    url,
                ]
            )
            check(data, digest, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as out:
                out.write(data)
        check(path.read_bytes(), digest, name)
        print("verified", name)
    if editions:
        f = folder / "editions/49.txt"
        if f.exists():
            check(f.read_bytes(), INBA49_TXT, f)
            print("verified", f)
        else:
            print("Also convert 49.doc to 49.txt as described in reproduction.md.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--editions", action="store_true", help="Include the optional edition checks"
    )
    parser.add_argument(
        "--download",
        action="store_true",
        help="Use curl to request missing public inputs",
    )
    args = parser.parse_args()
    stage(args.folder, args.editions, args.download)
