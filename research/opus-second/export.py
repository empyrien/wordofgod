"""Export compact reproducible results, or compare a clean run with the saved evidence.

Run only after masked reading. Does not copy the inventory, session logs or caches.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def data(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(item):
    return json.dumps(item, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def table(fields, rows):
    dest = io.StringIO()
    writer = csv.writer(dest, lineterminator="\n")
    writer.writerow(fields.split())
    writer.writerows(rows)
    return dest.getvalue()


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def ledger(out):
    """Checksums for deterministic run files, including indexes and the original masked packet."""
    for path in sorted(out.rglob("*")):
        rel = path.relative_to(out).as_posix()
        if (not path.is_file() or rel == "log.txt"
                or rel.startswith(("packet/judged/", "packet/next/", "reserve/"))):
            continue
        if path.suffix not in (".json", ".bin", ".tsv", ".txt", ".md"):
            continue
        yield (rel, path.stat().st_size, digest(path))


def lines(output, groups):
    vocab = (output / "text" / "names.txt").read_text(encoding="utf-8").splitlines()
    for kind, item in groups:
        if not item:
            continue
        run, text = item["run"], item["text"]
        first, last = text["first"], text["last"]
        continuation = item.get("next", {})
        yield [kind, first["pin"], first["paragraph"], first["word"], last["word"],
               first["record_word"], last["record_word"], item.get("doubt") or "",
               run["score"], text["second"], "".join(map(str, run["changed"])),
               " ".join("_" if n is None else str(n) for n in text["joins"]),
               continuation.get("gain", ""),
               " ".join(vocab[n] for n in continuation.get("words", [])),
               continuation.get("missing", "")]


def results(out):
    frozen = data(out / "frozen.json")
    if frozen["synthetic"]:
        raise ValueError("Use the pinned inventory for the public record")
    for name in ("frozen", "prepared", "threshold", "calibration", "tests", "maps/selected"):
        yield name.split("/")[-1] + ".json", dump(data(out / (name + ".json")))
    yield "files.csv", table("file bytes sha256", ledger(out))
    a = data(out / "real/prayer.json")
    yield "prayer-controls.csv", table("pin first_in_record score", (
        [x["pin"], x["first"], x["score"]] for x in a["others"]))
    planted = data(out / "calibration/planted.json")
    yield "planted.json", dump(planted)

    def selected():
        yield "prayer crossing", a.get("passage")
        for name, directory in [("real", out / "real")] + [
                (f"{i:02d}", out / "controls" / f"{i:02d}") for i in range(1, 100)]:
            yield name + " max", data(directory / "best.json")
            for x in data(directory / "passages.json"):
                yield name + " crossing", x
    yield "runs.csv", table(
        "source pin paragraph first last first_in_record last_in_record exclusion "
        "score output changed joins next_score next_words stop",
        lines(out, selected()))
    copies = data(out / "real/copies.json")
    fields = "passage first_word_of_passage pin paragraph word record_word words score"
    yield "parallels.csv", table(fields, ([row[k] for k in fields.split()] for row in copies))
    yield "proximity-by-family.csv", table("family near far", (
        [family] + row["all"] for family, row in data(out / "real/beside.json")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("--write", type=Path, help="write evidence to a new directory instead of testing")
    args = p.parse_args()
    if args.write:
        args.write.mkdir(parents=True, exist_ok=False)
    failures = []
    count = 0
    for name, text in results(args.run):
        count += 1
        if args.write:
            (args.write / name).write_bytes(text.encode("utf-8"))
        elif (HERE / "evidence" / name).read_bytes() != text.encode("utf-8"):
            failures.append(name)
    if failures:
        raise SystemExit("Mismatch: " + ", ".join(failures))
    print(f"{'Saved' if args.write else 'Verified'} {count} evidence files.")


if __name__ == "__main__":
    main()
