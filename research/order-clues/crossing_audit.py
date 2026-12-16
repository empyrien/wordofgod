"""Combine the three reading packets. Optionally emit the unlabelled text with its key locally."""

from collections import Counter
import json
from pathlib import Path
import sys

from crossing import build, sha256, HASHES, write, val, structure
from crossing_grade import overlap, gate
from crossing_high import recovered
from crossing_sermon import joint

HERE = Path(__file__).resolve().parent
PACKS = ["crossing", "crossing-all", "high-hamza/crossing"]


def fetch(path):
    return json.loads((HERE / path).read_text(encoding="utf8"))


def cases(original, show=False):
    assert sha256(Path(original).read_bytes()).hexdigest() == HASHES[0]
    base, _ = build(original)
    high, _ = recovered(original)
    assert not (base.keys() & high.keys())
    corpus = {**base, **high}
    result = {}
    participants, halves, ordered = set(), Counter(), Counter()
    spans, counts, probes = {}, {}, []
    ranked = {
        (e["pin"], e["n"])
        for e in fetch(PACKS[-1] + "-packets.json")["scores"][0]["selected"]
    }
    for prefix in PACKS:
        labels = fetch(prefix + "-packets.json")["labels"]
        ratings = fetch(prefix + "-votes.json")
        assert labels.keys() == ratings.keys()
        for uid, x in labels.items():
            k, n = x["pin"], x["n"]
            arm = x["role"] if x["remainder"] == 0 else "alternate-" + x["role"]
            tag = prefix
            if prefix == PACKS[-1] and arm in ("original", "exchange", "prose"):
                tag += "-ranked" if (k, n) in ranked else "-rest"
            counts.setdefault(tag, {}).setdefault(arm, [0, 0])
            counts[tag][arm][0] += gate(ratings[uid])
            counts[tag][arm][1] += 1
            text = " ".join(corpus[k, p][i - 1] for p, i in x["source"])
            assert (
                len(text.split()) == 8
                and sha256(text.encode()).hexdigest() == x["sha256"]
            )
            a, b = overlap(ratings[uid])
            if show:
                print(prefix, uid, arm, k, n, x["source"], a, b, text, sep="\t")
            if arm in ("original", "exchange"):
                length = b - a + 1 if a else 0
                spans.setdefault(arm, Counter())[length] += 1
                if length >= 5:
                    probes.append([prefix, uid, arm, k, n, a, b])
            if arm == "original":
                assert (k, n) not in participants
                participants.add((k, n))
                for offset in (0, 4):
                    h = tuple(tuple(pair) for pair in x["source"][offset : offset + 4])
                    halves[k, h] += 1
                ordered[text] += 1
                # Independent direct check of both halves against the pinned paragraph.
                for j in (n, n + 1):
                    w = corpus[k, j]
                    hit = [
                        i for i in structure(w) if sum(val(z) for z in w[:i]) % 19 == 0
                    ]
                    assert [p for m, p in x["source"] if j == m] == (
                        hit[-4:] if j == n else hit[:4]
                    )
    result.update(
        boundaries=len(participants),
        works=len({k for k, n in participants}),
        repeated_halves=sum(v > 1 for v in halves.values()),
        distinct_outputs=len(ordered),
        counts=counts,
        common_span=spans,
        at_least_five=probes,
    )
    variants = {}
    w = high["BH00339", 12]
    assert w[0] == "وحين" and w[10] == "باطراف"
    variants["BH00339_12"] = dict(
        inventory=joint(w),
        without_initial_waw=joint((w[0][1:],) + w[1:]),
        separate_preposition=joint(w[:10] + ("به", "اطراف") + w[11:]),
    )
    u, v = high["BH00029", 8], high["BH00029", 9]
    assert v[:2] == ("پنج", "سال")

    def zero(w):
        total, marks = 0, []
        allowed = set(structure(w))
        for j, x in enumerate(w, 1):
            total += val(x) - x.count("\u0674")
            if total % 19 == 0 and j in allowed:
                marks.append([j, x, total])
        return marks

    joined = joint(u + v)
    carry = sum(map(val, u))
    carried = [
        [j, v[j - 1]] for j in structure(v) if (carry + sum(map(val, v[:j]))) % 19 == 0
    ]
    variants["BH00029_8_9"] = dict(
        inventory=[joint(u), joint(v)],
        count_high_as_zero=[zero(u), zero(v)],
        join_first_two=joint(("پنجسال",) + v[2:]),
        arithmetic_carry_only=carried,
        no_reset_first_four_after=[row for row in joined if row[0] > len(u)][:4],
    )
    result["sensitivity"] = variants
    return result


if __name__ == "__main__":
    result = cases(sys.argv[1], "--show" in sys.argv)
    if "--show" not in sys.argv:
        write(result, Path(sys.argv[2]) / "crossing-summary.json")
