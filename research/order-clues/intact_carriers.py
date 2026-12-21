"""Plant intact prose in temporary paragraph copies and report position recovery."""

from bisect import bisect_right
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from distance_cases import build, excerpts, reservations
from distance_model import SCALE, training
from intact_middle import inherited, windows
from intact_scores import score
from intact_spans import REQUIRE, cuts, payload
from number_lookup import write


HERE = Path(__file__).resolve().parent
PLACEMENTS = ("dispersed", "end", "beginning", "distinct")


def anchors(words, ps, width):
    size = 2 * width
    packed = defaultdict(list)
    for lo, hi in zip(ps, ps[1:]):
        for j in range(lo, hi - size + 1):
            positions = packed[words[j : j + size]]
            if not positions or j >= positions[-1] + size:
                positions.append(j)
    return sorted(
        ((tag, hits) for tag, hits in packed.items() if len(hits) >= REQUIRE[width]),
        key=lambda item: (-len(item[1]), item[1][0]),
    )


def plant(words, ps, width, pieces, tags, placement):
    if placement == "beginning":
        insert = [0] * 6
    elif placement == "end":
        insert = [len(ps) - 1] * 6
    else:
        insert = [bisect_right(ps, i * len(words) // 7) for i in range(1, 7)]
    additions = defaultdict(list)
    for slot, tag, piece in zip(insert, tags, pieces):
        additions[slot].append((tag, piece))
    modified = []
    starts = [0]
    targets = []
    for j, lo in enumerate(ps):
        for tag, piece in additions[j]:
            left = len(modified) + width
            targets.append((left, left + len(piece)))
            modified.extend(tag[:width] + piece + tag[width:])
            starts.append(len(modified))
        if j + 1 < len(ps):
            modified.extend(words[lo : ps[j + 1]])
            starts.append(len(modified))
    assert len(targets) == 6 and len(starts) == len(ps) + 6
    return tuple(modified), starts, targets


def overlap(block, targets):
    return (
        len(set(block).intersection(targets)),
        sum(max(0, min(b, d) - max(a, c)) for a, b in block for c, d in targets),
    )


def block_scores(model, words, block):
    bits = [words[a:b] for a, b in block]
    full, _ = score(model, bits)
    copied = inherited(bits, [words[a - 1] for a, _ in block], [words[b] for _, b in block])
    middle, eligible, inherited_joins = windows(np.array(full["directed"]), copied)
    return full, middle, eligible, inherited_joins[0]


def rank(scores):
    observed = scores[0]
    return dict(
        observed=int(observed),
        better=int(np.count_nonzero(scores > observed)),
        tied=int(np.count_nonzero(scores == observed)),
    )


def compare(model, words, blocks, index, hurdles):
    full, middle, eligible, copied = block_scores(model, words, blocks[index])
    result = {
        "full": {k: full[k] for k in ("observed", "better", "tied")},
        "middle_all": rank(middle[0]),
        "middle_novel": rank(middle[1]),
        "middle_hard": rank(middle[1, eligible]) if eligible[0] else None,
    }
    alternatives = [
        block_scores(model, words, block) for j, block in enumerate(blocks) if j != index
    ]
    other = {
        "full": [item[0]["observed"] for item in alternatives],
        "middle_all": [int(item[1][0, 0]) for item in alternatives],
        "middle_novel": [int(item[1][1, 0]) for item in alternatives],
        "middle_hard": [int(item[1][1, 0]) for item in alternatives if item[2][0]],
    }
    for key, entry in result.items():
        if entry is not None:
            entry["other_blocks_at_least_as_good"] = sum(
                value >= entry["observed"] for value in other[key]
            )
            entry["other_block_maximum"] = max(other[key], default=None)
            entry["beats_BH"] = entry["observed"] > hurdles[key]
            entry["matches_or_beats_BH"] = entry["observed"] >= hurdles[key]
    return dict(
        **result,
        eligible_orders=int(eligible.sum()),
        inherited_joins=copied.tolist(),
    )


def trial(model, words, ps, width, pieces, selected, placement, hurdles):
    tags = [tag for tag, _ in selected]
    if placement != "distinct":
        tags *= 6
    modified, starts, targets = plant(words, ps, width, pieces, tags, placement)
    kept, count = cuts(modified, starts, width)
    blocks = [kept[j : j + 6] for j in range(0, len(kept) - 5, 6)]
    exact = [target in kept for target in targets]
    recovered = kept.index(targets[0]) if exact[0] else None
    consecutive = recovered is not None and kept[recovered : recovered + 6] == targets
    index = recovered // 6 if consecutive and recovered % 6 == 0 else None
    overlaps = [overlap(block, targets) for block in blocks]
    return dict(
        sha256=sha256(payload([modified, starts])).hexdigest(),
        alternatives=count,
        selections=len(kept),
        blocks=len(blocks),
        target_spans=targets,
        recovered=exact,
        all_recovered=all(exact),
        consecutive=consecutive,
        exact_block=index,
        best_piece_overlap=max((a for a, _ in overlaps), default=0),
        best_token_overlap=max((b for _, b in overlaps), default=0),
        scores=compare(model, modified, blocks, index, hurdles) if index is not None else None,
    )


def original_hurdles(paths):
    from intact_spans import fetch, load

    original = json.loads((HERE / "intact.json").read_text())
    middle_original = json.loads((HERE / "intact-middle.json").read_text())
    layout = load("intact-spans.json.gz")
    blocks = load("intact-blocks.json.gz")
    for key, obj in (("spans", layout), ("blocks", blocks)):
        assert sha256(payload(obj)).hexdigest() == original["hash_uncompressed"][key]
    panels = {k: v for k, v in layout["panels"].items() if k.endswith("BH")}
    word_map = fetch(paths, panels)
    report = {}
    for label, panel in panels.items():
        records = {r["pin"]: r for r in panel["chosen"]}
        maxima = defaultdict(list)
        for row in blocks[label]:
            record = records[row["pin"]]
            words = word_map[row["pin"]]
            j = row["first_piece"] - 1
            locations = record["locations"][j : j + 6]
            bits = [words[a - 1 : b] for a, b, _, _ in locations]
            copied = inherited(
                bits,
                [words[a - 2] for a, _, _, _ in locations],
                [words[b] for _, b, _, _ in locations],
            )
            middle, eligible, _ = windows(np.array(row["directed"]), copied)
            maxima["full"].append(row["observed"])
            maxima["middle_all"].append(int(middle[0, 0]))
            maxima["middle_novel"].append(int(middle[1, 0]))
            if eligible[0]:
                maxima["middle_hard"].append(int(middle[1, 0]))
        hurdle = {key: max(values) for key, values in maxima.items()}
        assert hurdle["full"] == original["panels"][label]["randomization"]["maximum"]["observed"]
        assert hurdle["middle_hard"] == middle_original["panels"][label]["maximum"]["numerator"]
        report[label] = hurdle
    return report


def run(paths):
    model, training_stats = training(paths[:2])
    prior = json.loads((HERE / "distance-model.json").read_text())
    assert all(prior[k] == value for k, value in training_stats.items())
    hurdles = original_hurdles(paths)
    hosts, sources, _ = reservations(paths[0])
    by_pin = {book.k: book for books in hosts.values() for book, _ in books}
    controls = json.loads((HERE / "intact.json").read_text())["positive"]
    rows = []
    authored = excerpts(HERE / "distance-prose.tsv")
    for meta, _, target in build(hosts, sources, authored):
        if meta["length"] != 45 or meta["change"] != "intact":
            continue
        book = by_pin[meta["host"]]
        words = tuple(book.w)
        row = {k: meta[k] for k in ("id", "language", "kind", "host")}
        row["host_sha256"] = sha256(payload([words, book.p])).hexdigest()
        row["rules"] = {}
        for width, need in REQUIRE.items():
            first, size = (13, 3) if width == 2 else (19, 1)
            pieces = [target[j : j + size] for j in range(first, first + 6 * size, size)]
            choices = anchors(words, book.p, width)
            conditions = {}
            for placement in PLACEMENTS:
                count = 6 if placement == "distinct" else 1
                conditions[placement] = (
                    trial(
                        model,
                        words,
                        book.p,
                        width,
                        pieces,
                        choices[:count],
                        placement,
                        hurdles[f"{width}BH"],
                    )
                    if len(choices) >= count
                    else None
                )
            row["rules"][str(width)] = dict(
                eligible_strings=len(choices),
                anchors=[
                    dict(occurrences=len(hits), witnesses=hits[:need]) for _, hits in choices[:6]
                ],
                conditions=conditions,
            )
        rows.append(row)
    assert [row["id"] for row in rows] == [row["id"] for row in controls]
    return dict(
        position_convention="Zero-based half-open token spans and zero-based block indices",
        score_divisors=dict(full=SCALE, middle=24 * SCALE),
        original_BH_hurdles=hurdles,
        cases=rows,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
