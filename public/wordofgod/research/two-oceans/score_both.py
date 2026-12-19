"""Run the frozen score.py on both samples together and on the second alone. Usage: python3 score_both.py [--power]"""
import contextlib, csv, io, shutil, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
import score
HERE = Path(__file__).resolve().parent
MORE = {"places.csv": "places-more.csv", "terms-1.csv": "terms-more-1.csv", "terms-2.csv": "terms-more-2.csv"}


def run(keep, name):
    def read(file):
        out = {}
        for f in (file, MORE.get(file)):
            if f:
                with (HERE / f).open(encoding="utf-8", newline="") as fh:
                    out.update({r["id"]: r for r in csv.DictReader(fh) if r["id"][0] in keep})
        return out
    with tempfile.TemporaryDirectory() as tmp:
        score.read, score.HERE = read, Path(tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            score.main()
        made = "power.json" if "--power" in sys.argv else "result.json"
        target = HERE / f"{made[:-5]}-{name}.json"
        shutil.copy(Path(tmp) / made, target)
        print(name, target.read_text(encoding="utf-8"))


run("EF", "both")
run("F", "second")
