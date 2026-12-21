"""Rebuild the recent word-order comparisons in temporary storage and verify their scores."""

import argparse
from pathlib import Path
import json
from rerun import workspace


def replay(q, paths, xml, plate, image_python):
    local = paths[0]
    brl = xml / "brl.xhtml"
    sels = xml / "bab-sel.xhtml"

    def score(program, *args, stem=None, ledger=None):
        stem = stem or program.replace("_", "-")
        files = [(ledger or stem + "-ledger") + ".json.gz", stem + ".json"]
        q.stage(program, *args, *files, outputs=files, allow_key_order=True)

    def votes(program, stem, *args):
        location = q.root / stem
        m = q.file(program, *args, location, name=stem + "-packets.json")
        q.stage(program, "--check", location, m, stem + "-votes.json")

    if (q.lab / "keep_packets.py").exists():
        votes("keep_packets", "keep", local)
    score("mirror_verbs", *paths, sels, ledger="mirror-details")
    score("three_ends", *paths, sels, ledger="three-ends-details")
    score("ends_shuffle", *paths, ledger="ends-draws")
    score("five_links", *paths, sels, ledger="five-ledger")
    score("five_paths", ledger="five-paths-details")
    q.file("five_conditional")
    score("five_ratios", ledger="ratio-draws")
    q.file("five_calls", local, brl)
    score("five_inflected", *paths, ledger="inflected-details")
    score("inflected_runs")
    score("araf_clauses", local, ledger="four-cuts")
    score("araf_ranks", local)
    score("araf_quotes", *paths, brl)
    score("araf_parts", *paths)
    score("paired_offsets", *paths)
    votes("margin_read", "margin", local)
    score("matched_language", local)
    q.file("unbroken_pairs", *paths)
    score("unseen_joins", *paths)
    if plate:
        files = ["praise-strip-ledger.json.gz", "praise-strip.json"]
        q.stage("praise_strip", plate, *files, outputs=files, py=image_python)
    score("two_streams", *paths)
    votes("two_stream_read", "two-streams", *paths)
    q.file("two_stream_words", *paths, name="two-streams-words.json")
    check(q.lab)


def check(folder):
    # Independently reconstruct the favorable counts and the conservative multiplicity bound.
    def data(f):
        return json.loads((folder / (f + ".json")).read_text())

    z = data("two-streams")
    g = data("two-streams-votes")
    h = data("two-streams-packets")
    assert len(h["rows"]) == len({t["uid"] for t in h["rows"]}) == 74
    assert sum(map(len, g["reports"].values())) == 148
    cases = {}
    for v in h["rows"]:
        a, b = [g["reports"][t][v["uid"]] for t in v["labels"]]
        p = max(a["start"], b["start"])
        r = min(a["end"], b["end"])
        ok = (
            a["category"] in ("F", "P")
            and b["category"] in ("F", "P")
            and r - p >= 5
            and sum(p <= s < r for s in [2, 4, 6]) >= 2
        )
        if v["group"] == "ordinary" or (v["group"] == "top" and v["pin"][:2] in ["BB", "BH"]):
            cases.setdefault((v["group"], v["role"]), []).append(ok)
    assert [sum(cases["ordinary", v]) for v in ("actual", "swap", "other")] == [7, 0, 4]
    assert len(cases["top", "actual"]) == 6 and not any(cases["top", "actual"])
    x = [z["collections"][s] for s in ("BB", "BH")]
    assert sum(r["streams"] for r in x) == 262
    assert 262 / 576 > 0.05
    assert sum(r["fill"]["first"] for r in x) == 50
    assert sum(r["controls"] - r["fill"]["only"] for r in x) == 60
    assert z["tests"]["BH/full/together"]["mean"] == 0.5


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("local", "ab", "comparison", "xml"):
        ap.add_argument(name, type=Path)
    ap.add_argument("--plate", type=Path)
    ap.add_argument("--image-python", type=Path)
    t = ap.parse_args()
    with workspace() as q:
        replay(
            q,
            [v.resolve() for v in (t.local, t.ab, t.comparison)],
            t.xml.resolve(),
            t.plate and t.plate.resolve(),
            t.image_python and t.image_python.absolute(),
        )
