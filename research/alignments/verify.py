"""Rebuild the published evidence in an empty directory. Images and ratings are inputs."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

from sentences import HERE
from materials import cache, load
from grade import validate, write_result


PUBLISHED = HERE / "results"
SHEETS = [
    "016ea4b4539b3638e1a40ca643d336a0d79ddb52927ce390a8246dedbc30cf42",
    "5725f00eb5d90e0449fad165aed6e993af152aa6fca876a3fb64c6880d3040f1",
]


def check_chart(original):
    """Re-extract all chart labels from the pinned original paragraphs."""
    source = {n: text.split() for k, n, text in cache(original) if k == "BB00016"}
    grid = load(HERE.parent / "last-gate/key.json")["chart"]
    assert len(grid) == 361
    assert {(u, g) for u, g, *_ in grid} == {
        (u, g) for u in range(1, 20) for g in range(1, 20)
    }
    for u, g, n, w, *_ in grid:
        assert n == 46 + 20 * (u - 1) + g
        row = source[n]
        words = [
            row[j + 2]
            for j in range(len(row) - 3)
            if row[j : j + 2] == ["قل", "الله"] and row[j + 3] == "فوق"
        ]
        assert words == [w], (u, g, n, w, words)
    print("Checked all 361 chart entries against BB00016.", flush=True)


def replay_votes(out):
    votes = load(PUBLISHED / "judgments.json")["items"]
    files = []
    assert len(votes) == 72
    for j, expected in enumerate(SHEETS):
        packet = out / f"sentences-{j + 1}.tsv"
        assert sha256(packet.read_bytes()).hexdigest() == expected
        f = f"votes-{j + 1}.tsv"
        (out / f).write_text(
            "".join(
                q + "\t" + "\t".join(map(str, item["judgments"][j])) + "\n"
                for q, item in votes.items()
            ),
            encoding="utf8",
        )
        files.append(f)
    write_result(out, ["sentences"], files, out / "judgments.json")
    validate(out / "judgments.json")


def replay(volumes, original, related, collection, quran, legacy, scans, images=False):
    with TemporaryDirectory() as tmp:
        out = Path(tmp)

        def step(tool, *args):
            print("Rebuilding", tool, flush=True)
            subprocess.run(
                [sys.executable, "-B", HERE / (tool + ".py"), *args],
                cwd=out,
                check=True,
            )

        step("checks")
        step("sentences", volumes, out)
        step("structures", volumes, out)
        step("reading", volumes, original, related, out)
        replay_votes(out)
        step("coherence", volumes, original, related, out)
        step("paragraphs", volumes, out)
        step("witness", volumes, collection, original, legacy, out)
        step("neighbors", volumes, original, collection, out)
        step("rectangles", collection, out)
        step("refrains", volumes, original, quran, out)
        step("turns", volumes, original, out)
        step("copies", out, scans, legacy, *(["--images"] if images else []))
        step("agreement", out)
        step("dependency", out)
        step("responses", original, out)
        step("pieces", original, volumes, legacy, out)
        step("reverse", original, out)
        step("citations", original, quran, out)
        step("rows", original, related, collection, out)
        step("caption", original, quran, out)
        step("blinds", "--out", out)
        step("streams", collection, original, out)
        step("placements", original, out)
        step("addresses", original, quran, out)
        step("anchors19", original, related, quran, out)
        step("quotes19", original, related, collection, quran, out)
        step("sectors", out)
        step("parallel", original, out)
        step("spellings", collection, volumes, out)
        step("name_band", original, collection, out)
        step("savuj", "--out", out)
        step("square", out)
        step("inverse", out)
        step("letters", quran, out)
        step("transfer", quran, original, collection, out)
        step("konya", quran, original, out)
        # ink.json.gz is the observation matrix, like the archived reader calls.
        # Regenerate it from the original images with ink.py separately.
        step("hand", quran, out)
        step("fifteen", original, related, out)
        step("two_scales", original, related, collection, out)
        step("remainder", original, related, out)
        step("witr", original, related, collection, out)
        step("anywhere", original, out)
        step("unseen", volumes, original, related, out, out / "blind-letters.tsv")
        step("judgments", out)
        step("triples", volumes, original, related, out)
        step("consistency", original, out)
        step("patterns", original, related, out)
        step("usage", original, related, quran, out)
        step("paths", out)
        step("alif", volumes, original, related, quran, out)
        step("joined", volumes, original, related, quran, collection, out)
        step("alternatives", volumes, original, out)
        for name in ("six_orders", "nineteen_titles", "greatest", "omissions", "mean"):
            step(name, volumes, original, related, quran, out)
        check_chart(original)
        step("chart", out)
        step("title_place", original, out)
        step("two_means", volumes, original, related, quran, legacy, out)
        for name in ("title_order", "repeat_titles", "anchored_end"):
            step(name, volumes, original, related, quran, out)

        files = {p.name for p in PUBLISHED.iterdir() if not p.name.startswith(".")}
        built = {
            p.name
            for p in out.iterdir()
            if (
                p.name.endswith((".json", ".json.gz"))
                and p.name != "sentences-key.json"
            )
            or p.name in {"units.tsv", "parallels.tsv", "overlap.tsv"}
        }
        if files != built:
            raise ValueError((files - built, built - files))

        def record(p):
            return p.read_bytes() if p.suffix == ".tsv" else load(p)

        missed = [f for f in sorted(files) if record(PUBLISHED / f) != record(out / f)]
        print(len(files), "files checked, discrepancies", missed, flush=True)
        if missed:
            raise ValueError(missed)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Please enable Python assertions")
    parser = ArgumentParser(description=__doc__)
    labels = "volumes original related collection quran legacy scans".split()
    for key in labels:
        parser.add_argument(key, type=Path)
    parser.add_argument("--images", action="store_true")
    opts = parser.parse_args()
    replay(*(getattr(opts, arg).resolve() for arg in labels), images=opts.images)
