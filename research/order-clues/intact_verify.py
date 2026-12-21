"""Rebuild interruption tests and recompute masked-review statistics."""

from pathlib import Path
import argparse
import json
from rerun import workspace


def packet(q, script, paths, name, *mode):
    folder = q.root / name
    folder.mkdir()
    path = q.file(script, *mode, *paths, folder, name=name + "-review.json")
    q.stage(script, "--check", folder, path, name + "-votes.json")


def replay(q, paths, xml):
    q.file("intact_spans", *paths, name="intact-spans.json.gz")
    q.stage(
        "intact",
        *paths,
        "intact-blocks.json.gz",
        "intact.json",
        outputs="intact-blocks.json.gz intact.json",
    )
    packet(q, "intact_read", paths, "intact")
    q.file("intact_middle", *paths)
    packet(q, "intact_read", paths, "middle", "--middle")
    q.file("intact_examples", *paths, xml / "brl.xhtml")
    for program in ("intact_gaps", "intact_carriers"):
        q.file(program, *paths)
    q.file("shared_frames", *paths, name="shared-spans.json.gz")
    q.file("shared_scan", *paths, name="shared-frames.json")
    packet(q, "shared_read", paths, "shared")
    q.file("shared_carriers", *paths)
    q.stage(
        "temple_controls",
        *paths,
        "temple-controls.json",
        outputs="temple-controls.json temple-details.json.gz",
    )
    q.file("temple", paths[0], xml / "summ.xhtml", xml / "summ-e.xhtml")
    q.file("paired_address", *paths, xml / "bab-sel.xhtml")
    q.file("intrusion_carriers", *paths)
    q.file("intrusion_challenge", *paths)
    q.file("intrusion_pairs")
    q.file("intrusion", *paths)
    packet(q, "intrusion_read", paths, "intrusion")
    q.file("after_if", *paths, q.root / "if")
    q.stage("after_if", "--check", q.root / "if", "after-if.json", "after-if-votes.json")
    q.file("if_witness", *paths, xml / "badi-ocean.html")
    # Check the tail from the two saved comparison maxima, without using the scoring engine.
    stats = json.loads((q.lab / "intrusion.json").read_text())
    for p in stats["panels"].values():
        a, b = p["comparison_peaks"]
        z = p["combined"]
        if len(a) != len(b) or len(a) != stats["reps"]:
            raise ValueError("replicate count")
        if z["maximum"] is not None:
            n = sum(max(i, j) >= z["maximum"] for i, j in zip(a, b))
            if z["tail"] != (1 + n) / (1 + len(a)):
                raise ValueError("combined maximum tail")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("local", "ab", "comparison", "xml"):
        parser.add_argument(name, type=Path)
    t = parser.parse_args()
    with workspace() as q:
        replay(q, [x.resolve() for x in (t.local, t.ab, t.comparison)], t.xml.resolve())


if __name__ == "__main__":
    main()
