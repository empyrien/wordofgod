"""Build and run the search.

python3 -B run.py COLLECTION WORKDIR prepare | null | plants | control | dev | real

WORKDIR holds the source text and the raw output (about 1 GB), so keep it outside the repository. The steps
run in this order. thresholds, calibration and power are made by analyse.py from the output.
"""

from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PLANTS = {31: ("L", 3), 32: ("W", 6), 33: ("P", 6), 34: ("K", 40), 35: ("G", 60)}  # copy: family, plants per cell and rule


def scan(work, name, *options):
    done = Path(str(work / name) + (".done"))
    if done.exists():
        return
    print(name, flush=True)
    result = subprocess.run([str(work / "scan"), str(work), str(work / name), "--threads", "10", *map(str, options)],
                            check=True, stderr=subprocess.PIPE, text=True)
    done.write_text(result.stderr)
    print(result.stderr, flush=True)


def main():
    collection, work, step = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if step == "prepare":
        subprocess.run([sys.executable, "-B", str(HERE / "prepare.py"), str(collection), str(work)], check=True)
        for name in ("classes", "scan"):
            subprocess.run(["clang", "-O3", "-march=native", "-Wall", "-o", str(work / name), str(HERE / f"{name}.c"), "-lm"], check=True)
        subprocess.run([str(work / "classes"), str(work / "corpus.bin"), str(work / "classes.bin")], check=True)
    if step == "null":
        for n in range(1, 31):
            scan(work, f"null_{n}.tsv", "--copy", n)
    if step == "plants":
        for n, (family, count) in PLANTS.items():
            scan(work, f"plants_{n}.tsv", "--copy", n, "--families", family, "--plants", count)
    if step == "control":
        scan(work, "control.tsv", "--rules", "control")
    if step == "dev":
        scan(work, "dev.tsv", "--folds", "0")
    if step == "real":
        scan(work, "real.tsv")


if __name__ == "__main__":
    main()
