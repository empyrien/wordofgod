"""Score the fixed Arabic river forecasts and enumerate length assignments."""

import json
import re
import unicodedata
import sys
from itertools import permutations
from pathlib import Path

from end361 import collected, panels
from number_words import all_original
from official_openings import parse
from rivers import AR, RIVERS
from stage import normalize

DESCRIPTIONS = dict(zip(RIVERS, ("غير اسن", "لم يتغير طعمه", "مصفي", "لذة للشاربين")))
BRIDGES = {"plural": "وانهار من", "singular": "ونهر من", "hybrid": "ونهر من"}
TARGETS = {"BH01787": "VMWH", "BH00084": "VMHW"}
OFFICIAL = {"881143300": "BH01787", "409395414": "BH00084"}


def compare(expected, actual):
    return [expected, actual, [a == b for a, b in zip(expected, actual)]]


def gaps(words, positions):
    return [words[a + 1 : b] for a, b in zip(positions, positions[1:])]


def alternatives(words, positions, order):
    actual = gaps(words, positions)
    reports = {}
    for variant, bridge in BRIDGES.items():
        desc = DESCRIPTIONS.copy()
        if variant == "singular":
            desc["M"] = "لم يتغير طعمها"
        expected = [(desc[x] + " " + bridge).split() for x in order[:-1]]
        internal = [compare(a, b) for a, b in zip(expected, actual)]
        before = words[max(0, positions[0] - 1) : positions[0]]
        after = words[positions[-1] + 1 : positions[-1] + 2]
        extra = [compare(["من"], before), compare(desc[order[-1]].split()[:1], after)]
        reports[variant] = {
            "internal_slots": internal,
            "outer_slots": extra,
            "internal_correct": sum(sum(c) for _, _, c in internal),
            "with_outer_correct": sum(sum(c) for _, _, c in internal + extra),
            "whole_gaps": [a == b for a, b, _ in internal],
            "whole_call": all(a == b for a, b, _ in internal + extra),
        }
    return reports


def starts(words, width):
    hits = [(i, AR[t]) for i, t in enumerate(words) if t in AR]
    for n, first in enumerate(hits):
        selected = [first]
        for i, t in hits[n + 1 :]:
            if i - first[0] >= width:
                break
            if t != selected[-1][1]:
                selected.append((i, t))
            if len(selected) == 4:
                break
        yield [i for i, _ in selected], "".join(t for _, t in selected)


def length_orders(words, pos, order):
    actual = gaps(words, pos)
    out = {}
    for units, measure in [("words", len), ("letters", lambda w: sum(map(len, w)))]:
        needed = [measure(w) for w in actual]
        for variant, bridge in BRIDGES.items():
            desc = DESCRIPTIONS.copy()
            if variant == "singular":
                desc["M"] = "لم يتغير طعمها"
            lengths = [measure((desc[x] + " " + bridge).split()) for x in RIVERS]
            assignments = [
                "".join(o)
                for o in permutations(RIVERS)
                if [lengths[RIVERS.index(t)] for t in o[:-1]] == needed
            ]
            out[units + "_" + variant] = {
                "gap_lengths": needed,
                "compatible_orders": assignments,
                "compatible_with_first_given": [o for o in assignments if o[0] == order[0]],
                "null_assignments_for_observed_order": sum(
                    list(a)[:3] == needed for a in permutations(lengths)
                ),
            }
    return out


def target(words, order):
    for pos, candidate in starts(words, 80):
        if candidate == order:
            return pos
    raise ValueError(order)


def local_descriptions(words, positions, order):
    return [
        compare(DESCRIPTIONS[t].split(), words[p + 1 : p + 1 + len(DESCRIPTIONS[t].split())])
        for p, t in zip(positions, order)
    ]


def written(raw):
    """Keep raw lexical spellings and diacritics without exporting paragraphs."""
    tokens = []
    for match in re.finditer(r"[\u0600-\u06ff]+", raw):
        token = "".join(c for c in match[0] if unicodedata.category(c)[0] in "LM" or c == "ـ")
        if normalize(token):
            tokens.append((normalize(token), token))
    joined = []
    for normalized, token in tokens:
        if joined and joined[-1][0] == "و":
            before, raw_before = joined.pop()
            joined.append((before + normalized, raw_before + " " + token))
        else:
            joined.append((normalized, token))
    return joined


def raw_targets(folder, observed):
    out = {}
    for k, n, raw in all_original(Path(folder)):
        if (k, n) in observed:
            words = written(raw)
            normalized = [a for a, _ in words]
            for left, expected in observed[k, n]:
                if normalized[left : left + len(expected)] != expected:
                    found = [
                        i
                        for i in range(len(words))
                        if normalized[i : i + len(expected)] == expected
                    ]
                    if len(found) != 1:
                        out.setdefault(k, []).append({"raw_alignment_candidates": len(found)})
                        continue
                    left = found[0]
                out.setdefault(k, []).append(
                    [n, left + 1, [b for _, b in words[left : left + len(expected)]]]
                )
    return out


def run(cache, more, it, inventory, official):
    scores = {}
    observed = {}
    lengths = []
    prefixes = []
    for k, words, _, at in collected(panels(cache, more, it)):
        for positions, order in starts(words, 80):
            if k.startswith("BH") and order[:2] in {"VM", "MV"}:
                prefixes.append([k, at(positions[0]), order])
            if len(set(order)) != 4:
                continue
            lengths.append([k, at(positions[0]), order, length_orders(words, positions, order)])
            if k == "BB00023" and at(positions[0])[0] == 16:
                scores[k] = alternatives(words, positions, order)
                p = positions[0] - 1
                n, j = at(p)
                observed[k, n] = [(j - 1, words[p : positions[-1] + 2])]
            if TARGETS.get(k) != order:
                continue
            begin, finish = positions[0] - 1, positions[-1] + 2
            start_para, start_word = at(begin)
            assert start_para == at(finish - 1)[0]
            if k == "BH01787":
                scores[k] = alternatives(words, positions, order)
                observed[k, start_para] = [(start_word - 1, words[begin:finish])]
            else:
                scores[k] = local_descriptions(words, positions, order)
                for p, (expected, _, _) in zip(positions, scores[k]):
                    n, j = at(p)
                    observed.setdefault((k, n), []).append(
                        (j - 1, words[p : p + 1 + len(expected)])
                    )
    brl = {}
    for ids, blocks in parse(official):
        for source in set(ids).intersection(OFFICIAL):
            k = OFFICIAL[source]
            words = sum((list(b) for b in blocks), [])
            order = TARGETS[k]
            pos = target(words, order)
            brl[k] = (alternatives if k == "BH01787" else local_descriptions)(words, pos, order)
    assert set(brl) == set(TARGETS), brl.keys()
    return {
        "normalized_inventory": scores,
        "inventory_written": raw_targets(inventory, observed),
        "normalized_brl": brl,
        "bh_vm_or_mv": prefixes,
        "bh_vm_count": sum(o.startswith("VM") for _, _, o in prefixes),
        "bh_vm_exact_intended_order": {
            order: sum(o == order for _, _, o in prefixes) for order in TARGETS.values()
        },
        "bh_vm_whole_calls": {
            variant: int(all(all(row[2]) for row in scores["BH00084"]))
            + int(scores["BH01787"][variant]["whole_call"])
            for variant in BRIDGES
        },
        "bh_vm_or_mv_count": len(prefixes),
        "bh_vm_or_mv_full": sum(len(set(o)) == 4 for _, _, o in prefixes),
        "tight_lengths": lengths,
    }


if __name__ == "__main__":
    result = run(*sys.argv[1:-1])
    Path(sys.argv[-1]).write_text(
        json.dumps(result, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
