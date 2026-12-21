"""Check the research indexes and replay a worked example. Offline by default."""

import argparse
from hashlib import sha256
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PIN = ROOT / "research/partial-inventory/snapshot.json"


def check_guide():
    guide = (ROOT / "START_HERE.md").read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)]+)\)", guide):
        path = link.split("#", 1)[0]
        if path and "://" not in path and not (ROOT / path).is_file():
            raise SystemExit(f"Broken contributor guide link: {link}")


def verify_file(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit(
            f"SHA-256 mismatch for {path}. No replacement made. "
            "Use --fetch with a new collection directory for the pinned version."
        )


def prepare(folder, fetch):
    pin = json.loads(PIN.read_text(encoding="utf-8"))
    hashes = pin["sha256"]
    missing = []
    for name, digest in hashes.items():
        if Path(name).name != name or not name.endswith(".tar"):
            raise SystemExit(f"Invalid snapshot filename: {name}")
        if (folder / name).exists():
            verify_file(folder / name, digest)
        else:
            missing.append(name)
    if missing and not fetch:
        raise SystemExit(
            f"Missing {', '.join(missing)} in {folder}. Add --fetch to download."
        )
    if missing:
        folder.mkdir(parents=True, exist_ok=True)
        repo = pin["repository"].removeprefix("https://github.com/")
        base = (
            f"https://raw.githubusercontent.com/{repo}/{pin['commit']}/data/collection"
        )
        with TemporaryDirectory(dir=folder) as tmp:
            for name in missing:
                print(f"Fetching {name}", flush=True)
                part = Path(tmp) / name
                subprocess.run(
                    [
                        "curl",
                        "--fail",
                        "--silent",
                        "--show-error",
                        "--location",
                        "--proto",
                        "=https",
                        "--retry",
                        "3",
                        "--max-time",
                        "180",
                        "--output",
                        str(part),
                        f"{base}/{name}",
                    ],
                    check=True,
                )
                verify_file(part, hashes[name])
                # Publish only a complete, verified file. Never replace an existing one.
                os.link(part, folder / name)
    print(f"Verified {len(hashes)} PI archives at {pin['commit']}.", flush=True)


def run(script, *args, quiet=False):
    command = [sys.executable, "-E", "-B", str(ROOT / script), *args]
    result = subprocess.run(
        command, cwd=ROOT, stdout=subprocess.PIPE if quiet else None
    )
    if result.returncode:
        if quiet:
            sys.stdout.buffer.write(result.stdout)
        raise SystemExit(f"Failed: {script}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--collection",
        type=Path,
        help="Also check the pinned PI tar files and replay BB00063",
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download missing PI files with curl (requires --collection)",
    )
    args = parser.parse_args()
    if args.fetch and not args.collection:
        parser.error("--fetch needs --collection PATH")
    check_guide()
    run("scripts/build_register.py", "--check")
    run("research/landscape/build.py", "--check")
    run("research/forty-and-eight/independent.py", quiet=True)
    print("Independent arithmetic check passed for the nineteen figures.", flush=True)
    if args.collection:
        folder = args.collection.expanduser().resolve()
        prepare(folder, args.fetch)
        run("research/the-third-clause/paired_days.py", str(folder))
        run("research/the-third-clause/verify.py", str(folder))


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
