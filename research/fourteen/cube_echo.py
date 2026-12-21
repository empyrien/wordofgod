"""Separate a suffix effect from an observed imperative in BH02691."""

from collections import Counter
from pathlib import Path
import json
import sys
from cube_words import abjad, normalize, paragraphs, records
from cube import predicted


def sample(folder):
    old = json.loads(Path(__file__).with_name("cube-words.json").read_text())["authors"]
    result = {}
    triples = {}
    for digit in range(1, 10):
        r = predicted(digit)
        for i in range(len(r) - 2):
            triples[tuple(r[i : i + 3])] = [
                digit,
                i + 1,
                r[i - 1] if i else None,
                r[i + 3] if i + 3 < len(r) else None,
            ]
    for auth, spec in old.items():
        counts = Counter()
        locs = []
        sites = []
        steps = []
        for k, meta, raw in records(folder, auth):
            if k in spec["excluded"]:
                continue
            for n, part in enumerate(paragraphs(raw), 1):
                words = normalize(part).split()
                nums = list(map(abjad, words))
                counts["words"] += len(nums)
                for i, key in enumerate(zip(nums, nums[1:], nums[2:])):
                    if key in triples:
                        steps.append(
                            dict(
                                start=[k, n, i + 1],
                                values=key,
                                table=triples[key],
                                adjacent=[
                                    nums[i - 1] if i else None,
                                    nums[i + 3] if i + 3 < len(nums) else None,
                                ],
                            )
                        )
                    cue = words[i + 1] == "فاذكر"
                    suffix = words[i + 2] == words[i] + "ي"
                    if cue:
                        counts["cue"] += 1
                        counts["cue_with_suffix"] += int(suffix)
                        counts["cue_after_thousand"] += int(key[0] == 1000)
                        sites.append([k, n, i + 1, key, suffix])
                    if suffix and None not in key:
                        assert key[2] == key[0] + 10
                        counts["suffix"] += 1
                        if key[1] == key[0] + 1:
                            counts["suffix_with_one"] += 1
                            locs.append([k, n, i + 1, key])
        assert (
            counts["words"] == spec["counts"]["words"]
            and len(steps) == spec["orders"][0]["three"]
        )
        result[auth] = dict(counts=counts, triples=steps, cues=sites, echoes=locs)
    return result


if __name__ == "__main__":
    print(json.dumps(sample(Path(sys.argv[1])), ensure_ascii=False, indent=2))
