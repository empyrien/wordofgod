"""Stage and verify the public electronic editions for a full comparison.
Usage: python prepare.py VOLUMES LEGACY SCANS [--fetch] [--images]
"""

from argparse import ArgumentParser
from pathlib import Path
from sentences import get, FILES, HERE
from materials import load
from witness import old
from copies import transcriptions, images


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("volumes", "legacy", "scans"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download missing edition files, never overwrite a changed one",
    )
    parser.add_argument(
        "--images",
        action="store_true",
        help="Include six large INBA scans and four images of the print",
    )
    args = parser.parse_args()
    if args.fetch:
        for p in (args.volumes, args.legacy, args.scans):
            p.mkdir(exist_ok=True, parents=True)
    for key in FILES:
        get(args.volumes, key, fetch=args.fetch)
    for name in ("ahm", "at"):
        old(args.legacy, name, args.fetch)
    transcriptions(args.scans, args.legacy, args.fetch)
    if args.images:
        images(args.scans, load(HERE / "readings.json"), args.fetch)
    print(
        "Verified the library and comparison editions"
        + (" and image checksums." if args.images else ".")
    )


if __name__ == "__main__":
    main()
