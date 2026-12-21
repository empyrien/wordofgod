"""Can a changed BB00003 context reach any eligible target in the paired-word study?"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import pairs as study  # noqa: E402
import corpus  # noqa: E402

EDITS = (
    (552, "شييء بقدرتك و امسكت", "شييء قبل ذلك و امسكت"),
    (552, "و امسكت كل", "و امسكت خلق كل"),
    (601, "مرتفعا يتخذ", "مرتفعا لم يتخذ"),
    (602, "قد خلق كل", "فخلق كل"),
)
DIGEST = "932dbf9908ace24ccdeb177fe3fd0d15e1e72d6f7d5e134494e7a3c176f62f20"


def source(directory, manifest):
    raw, = [archive.extractfile(member).read()
            for name, member, archive in corpus.archive(directory, manifest, "original-d.tar")
            if name == "BB00003.txt"]
    assert sha256(raw).hexdigest() == DIGEST
    text = corpus.inv.paragraphs(raw)
    return {i: corpus.inv.normalize(text[i - 1]).split() for i, _, _ in EDITS}


def adjusted(original, mask):
    changed = {n: " ".join(words) for n, words in original.items()}
    for bit, (n, old, new) in enumerate(EDITS):
        if mask & (1 << bit):
            # Whitespace sentinels keep edits within complete tokens at either boundary.
            s = f" {changed[n]} "
            assert s.count(f" {old} ") == 1, (mask, n, old)
            changed[n] = s.replace(f" {old} ", f" {new} ").strip()
    return {n: s.split() for n, s in changed.items()}


def contexts(paragraphs):
    # Source position is a citation, never a selection criterion. Include the left
    # word and unrestricted donor to catch even changes to the comparison model.
    return Counter((tail, side, prev, words[x])
                   for words in paragraphs.values()
                   for x, _, tail, side, prev in study.slots(words))


def target_key(context):
    tail, side, _, _ = context
    return tail, study.FLIP[side]


def run(args):
    original = source(args.base, corpus.OLD)
    assert original == source(args.update, corpus.NEW)
    base = contexts(original)
    delta = {}
    for mask in range(1, 1 << len(EDITS)):
        altered = contexts(adjusted(original, mask))
        delta[mask] = base - altered, altered - base
    affected = set().union(*(lost.keys() | gained.keys() for lost, gained in delta.values()))
    wanted = {target_key(item) for item in affected}
    by_target = defaultdict(set)
    seen, count, inspected = False, 0, 0
    for group, name, ps, _ in study.j.records(args):
        if name == "BB00003":
            assert group == "BB" and not seen
            assert all(ps[n] == original[n] for n in original)
            seen = True
        if not study.trial(group, name):
            continue
        count += 1
        for n, words in ps.items():
            for x, width, tail, side, _ in study.slots(words):
                inspected += 1
                if (tail, side) in wanted:
                    by_target[tail, side].add((name, study.j.position(n, x), width))
    assert seen and count == 7237
    print("BB00003.txt in both PI snapshots", DIGEST)
    print("Eligible works", count, "visible windows", inspected)
    print("Changes: 1 disputed ending, 2 extra creation word, 3 negation, 4 opening particle")
    print("Edits | source windows lost | gained | distinct target contexts to check | target windows reached")
    for mask, (lost, gained) in delta.items():
        keys = {target_key(k) for k in lost.keys() | gained.keys()}
        changed = "".join(str(i+1) for i in range(len(EDITS)) if mask & (1 << i))
        hits = set().union(*(by_target[k] for k in keys))
        print(changed, sum(lost.values()), sum(gained.values()), len(keys), len(hits), sep=" | ")
    print("Union of changed source contexts", len(affected))
    print("Source contexts eligible for the spelling rule", sum(
        bool(study.base(word, side)) for _, side, _, word in affected))
    print("Distinct target contexts", len(wanted))
    print("Target windows reached", len(set().union(*by_target.values())))
    for tail, side in sorted(wanted):
        print(tail + side, len(by_target[tail, side]), *sorted(by_target[tail, side]))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run this audit")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("update", type=Path)
    run(parser.parse_args())
