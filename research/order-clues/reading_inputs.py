"""Check the file versions used by the reading experiments, optionally fetching missing files."""

from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit
import argparse
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def read(stem):
    return json.loads((HERE / (stem + ".json")).read_text(encoding="utf8"))


def manifest():
    sources = {}
    for row in read("prayer-sources").values():
        name = row["url"].rsplit("/", 1)[1]
        sources["comparison/" + name] = row
    assert len(sources) == 10
    ref = read("temple-sources")
    for name, i in [("summ.xhtml", 0), ("summ-e.xhtml", 1), ("bab-sel.xhtml", -1)]:
        sources["texts/" + name] = ref[i]
    sources["texts/badi-ocean.html"] = read("after-if-sources")[0]
    sources["texts/brl.xhtml"] = dict(
        url="https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/additional-tablets-bahaullah.xhtml",
        sha256="238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7",
    )
    for name, row in sources.items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError(name)
        if (
            urlsplit(row["url"]).hostname
            not in ("raw.githubusercontent.com", "www.bahai.org", "oceanoflights.org")
            or urlsplit(row["url"]).scheme != "https"
        ):
            raise ValueError(name)
    return sources


def check(folder, download=False):
    failed = 0
    for name, row in manifest().items():
        dst = folder / name
        try:
            if dst.is_file():
                data = dst.read_bytes()
            elif download:
                print("Request", row["url"], flush=True)
                data = subprocess.check_output(
                    [
                        "curl",
                        "-q",
                        "--proto",
                        "=https",
                        "--fail",
                        "--silent",
                        "--show-error",
                        "--location",
                        "--max-time",
                        "90",
                        "--retry",
                        "2",
                        "--",
                        row["url"],
                    ]
                )
            else:
                raise FileNotFoundError(name)
            actual = sha256(data).hexdigest()
            if actual != row["sha256"]:
                raise ValueError(f"expected {row['sha256']}, got {actual}")
            if not dst.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                with dst.open("xb") as f:
                    f.write(data)
            print("Verified", name)
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            failed += 1
            print(name, exc, file=sys.stderr)
    return failed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder", type=Path, help="Private source directory (comparison and texts)"
    )
    parser.add_argument(
        "--download", action="store_true", help="Use curl to fetch missing public sources"
    )
    opt = parser.parse_args()
    if check(opt.folder, opt.download):
        raise SystemExit(1)
