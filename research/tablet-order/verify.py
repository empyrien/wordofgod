"""Replay the search in a separate, empty directory. No internet connection needed."""

import sys
import subprocess
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from materials import HERE, load
from grade import write_result, validate


def readers(temp, group, labels):
    expected = load(HERE / (group + "-readings.json"))
    assert {x["batch"] for x in expected["items"].values()} == set(labels)
    files = []
    # Only original judgments are reused. Rebuild IDs, words, sources and metrics.
    for r in (0, 1):
        name = f"votes-{group}-{r}.tsv"
        files.append(name)
        (temp / name).write_text(
            "".join(
                k + "\t" + "\t".join(map(str, d["judgments"][r])) + "\n"
                for k, d in expected["items"].items()
            ),
            encoding="utf8",
        )
    dest = temp / (group + "-readings.json")
    write_result(temp, labels, files, dest)
    validate(dest)
    assert load(dest) == expected, group


def replay(original, folder, commentary, xhtml, temp, resume=False, editions=None):
    temp.mkdir(exist_ok=True, parents=True)
    if temp == HERE or (not resume and any(temp.iterdir())):
        raise ValueError("Choose a new output directory for the replay")

    def run(file, *params):
        code = "-".join([file] + [x for x in params if isinstance(x, str)])
        log = temp / (code + ".out")
        if resume and (temp / (code + ".ok")).exists():
            print("already completed", code, flush=True)
            return
        print("running", code, flush=True)
        command = [sys.executable, "-B", str(HERE / (file + ".py"))] + list(
            map(str, params)
        )
        with log.open("w", encoding="utf8") as output:
            subprocess.run(command, cwd=temp, stdout=output, check=True)
        (temp / (code + ".ok")).touch()

    pair = [original, folder]
    three = pair + [xhtml]
    stage = temp / "profiles.json.gz"
    run("profiles", *pair, stage)
    run("pilot", stage)

    def resampling(part):
        run("ratios", part, stage, temp)
        run("ratio_trials", "blocks", part, stage, temp)
        run("ratio_trials", "alphabet", part, stage, temp)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(resampling, part) for part in ("explore", "reserve")]
        run("linear_path")
        run("transfer", stage)
        run("by_name", original, commentary, folder, temp)
        readers(temp, "names", ["explore", "reserve"])
        run("continuation", original, commentary, folder, temp)
        readers(temp, "continuation", ["long"])
        run("prayer_pool", *pair, temp / "flags.json")
        run("prayers", *pair, temp)
        run("prayer_audit", *pair)
        run("prayer_read", *pair, temp)
        readers(temp, "prayer", ["joins", "extra"])
        run("mirrors", *pair)
        run("rising", *pair, temp)
        readers(temp, "rising", ["rise-words", "rise-whole"])
        for f in futures:
            f.result()
    run("ratios", "finish", stage, temp, *pair)
    run("ratio_trials", "summary", temp)
    run("stability", *pair, stage)
    run("segmentation", *three, temp)
    run("ratio_read", *pair, temp)
    readers(temp, "ratio", ["rread"])
    run("volumes", *three)
    run("volume_test")
    run("volume_read", *three, temp)
    readers(temp, "volume", ["vread"])
    run("recite", *three, temp)
    readers(temp, "recite", ["recite"])
    run("dependency", *three)
    run("conditional", *three)
    run("archive", *three, temp)
    readers(temp, "archive", ["archive"])
    run("context", *three)
    run("return_probe", *three, temp)
    run("returns", *three)
    run("interior", *pair, commentary, temp)
    readers(temp, "interior", ["return176", "interior"])
    run("persian_frame", *pair, temp)
    run("persian", *pair, commentary, temp)
    readers(temp, "persian", ["persian-titles", "persian", "short"])
    run("bounty", *three, temp)
    readers(temp, "bounty", ["bounty", "extended"])
    run("nineteen", *pair, commentary, temp)
    run("slot_effect")
    run("key176", *three, temp)
    run("aligned", *pair)
    run("align_read", *pair, temp)
    readers(temp, "aligned", ["align"])
    run("align_null", *pair, temp)
    run("witnesses", *pair)
    run("recover", *pair, temp)
    readers(temp, "recover", ["recover"])
    run("spacing", *pair, temp)
    run("spacing_read", *pair, commentary, temp)
    readers(temp, "spacing", ["spacing"])
    run("convergence", *pair, temp)
    if editions is not None:
        run("editions", *pair, editions)
        run("main_text", *pair, editions)
    run("divisions", *pair, temp)
    readers(temp, "divisions", ["divisions"])
    run("external", *three, temp)
    run("windows", *pair, temp)
    run("window_audit", *pair, commentary, temp)
    readers(temp, "window", ["window"])
    run("published", *three, commentary, temp)
    run("placement", *three)
    run("tablet_openings", *three)
    run("opening_audit", *three)
    run("trace_paths", *three)
    run("boundary_witness", *three)
    compare(temp, editions)


def compare(temp, editions):
    pins = sorted(HERE.glob("*.json*"))
    if editions is None:
        skip = [p for p in pins if p.name.startswith(("edition-", "body-", "body."))]
        print("Optional INBA collation not run", [p.name for p in skip])
        pins = [p for p in pins if p not in skip]
    failed = []
    for f in pins:
        p = temp / f.name
        if not p.exists() or (p.read_bytes() != f.read_bytes() and load(f) != load(p)):
            failed.append(f.name)
    print(len(pins), "outputs checked, discrepancies", failed)
    if failed:
        raise ValueError(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("original", "collection", "commentary", "xhtml", "output"):
        parser.add_argument(key, type=lambda s: Path(s).resolve())
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume a partial local replay without repeating completed computations",
    )
    parser.add_argument(
        "--editions",
        type=lambda s: Path(s).resolve(),
        help="Directory of Afnan and published comparison texts for the additional manuscript tests",
    )
    a = parser.parse_args()
    replay(
        a.original, a.collection, a.commentary, a.xhtml, a.output, a.resume, a.editions
    )
