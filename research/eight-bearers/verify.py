"""Regenerate the inventory and compare the published data byte for byte."""

from pathlib import Path
from tempfile import TemporaryDirectory

from bearer_census import HERE, OUTPUTS, arguments, run


def main():
    args = arguments()
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        run(args.pi, args.school, args.quran, out)
        for name in OUTPUTS:
            actual = (out / name).read_bytes()
            expected = (args.output / name).read_bytes()
            if actual != expected:
                raise SystemExit(f"{name} differs from the regenerated inventory")
    print(f"Verified {', '.join(OUTPUTS)} in {HERE.name}")


if __name__ == "__main__":
    main()
