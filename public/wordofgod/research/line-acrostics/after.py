"""After the result: power when one letter in twenty is wrong, about the rate seen in the photographs.

Usage: python3 after.py SOURCES COLLECTION
"""

from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import run
from streams import ORDER, counts, half, load, model


def main():
    texts = load(sys.argv[2])
    run.G["text"] = model(counts(([c for p in t for w in p for c in w] for pin, t in texts if half(pin) == 1), ORDER), ORDER)
    run.prepare({n: run.pages_of(Path(sys.argv[1]) / f) for n, f in run.VOLUMES.items()})
    saved = json.loads((HERE / "power.json").read_text())["thresholds"]
    run.G["need"] = {tuple(k.rsplit(" ", 1)): v for k, v in saved.items()}
    run.G["phrases"] = run.phrases([t for pin, t in texts if half(pin) == 0], random.Random("phrases"))
    jobs = [(f, n, .05, r) for f in ("LF", "PF") for n in run.LENGTHS for r in range(400)]
    found = {}
    with ProcessPoolExecutor(16, mp_context=multiprocessing.get_context("fork")) as workers:
        for job, hit in workers.map(run.plant, jobs, chunksize=20):
            found[job[:2]] = found.get(job[:2], 0) + hit
    rows = [dict(family=f, length=n, noise=.05, found=v, runs=400) for (f, n), v in found.items()]
    (HERE / "after.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(rows)


if __name__ == "__main__":
    main()
