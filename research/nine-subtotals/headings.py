"""Screen the two first-row sequences, retaining the candidate forms even when the scan is uncertain."""

from collections import defaultdict, Counter
from pathlib import Path
import sys
from rows import save, c, normalized, value, HERE
from passages import raw_rows  # noqa: E402
from compare import FAMILY  # noqa: E402

NAME_SETS = {
    "above": "ماجد مجزي باسط وازع",
    "list": "ليوب دويم بساط عزز",
    "list_short": "ليوب دوم بساط عزز",
    "other_above": "ماجد دون باسط وازع",
}
EXPECTED = [48, 60, 72, 84]
PREFIXES = {"", "ال", "و", "ف", "ل", "ب", "ك", "يا"}
SPLIT = {"يا", "و", "ف", "ل", "ب", "ك", "ال"}
LEXICON = {s for phrase in NAME_SETS.values() for s in phrase.split()}
MATCHES = {p + x: x for p in PREFIXES for x in LEXICON}


def scan(words):
    # One prefix, attached or detached. Other material, including a digit,
    # interrupts the sequence. Allow separate invocations in each cell.
    hits = []
    for i, t in enumerate(words):
        if t not in MATCHES:
            continue
        seq = [MATCHES[t]]
        j = i + 1
        while j < len(words) and len(seq) < 4:
            if words[j] in MATCHES:
                seq.append(MATCHES[words[j]])
                j += 1
            elif words[j] in SPLIT and j + 1 < len(words) and words[j + 1] in LEXICON:
                seq.append(words[j + 1])
                j += 2
            else:
                break
            for key, phrase in NAME_SETS.items():
                ref = phrase.split()
                for start in range(5 - len(seq)):
                    if ref[start : start + len(seq)] == seq:
                        hits.append((key, i, j, " ".join(seq)))
    return hits


def inputs(base, school):
    for k, ps in raw_rows(base, school):
        yield k, ps, k
    for k, _, raw in c.inv.records(base):
        if FAMILY[k] != k:
            yield k, list(enumerate(c.inv.paragraphs(raw), 1)), FAMILY[k]


def run_head(base, school, out):
    counts = defaultdict(Counter)
    records = []
    singles = defaultdict(Counter)
    for k, ps, representative in inputs(base, school):
        panel = k[:2] if k == representative else k[:2] + "_alternate"
        counts[panel]["documents"] += 1
        for p, s in ps:
            w = normalized(s).split()
            counts[panel]["tokens"] += len(w)
            singles[panel].update(MATCHES[x] for x in w if x in MATCHES)
            for source, i, j, labels in scan(w):
                n = len(labels.split())
                counts[panel][source + "_" + str(n)] += 1
                records.append(
                    dict(
                        panel=panel,
                        record=k,
                        representative=representative,
                        p=p,
                        first_token=i + 1,
                        sequence=source,
                        length=n,
                        labels=labels,
                        matched=" ".join(w[i:j]),
                    )
                )
    save(
        out / "name_runs.json",
        dict(
            candidates={
                k: [value(w) for w in seq.split()] for k, seq in NAME_SETS.items()
            },
            singles=singles,
            counts=counts,
            hits=records,
        ),
    )
    return counts, records


if __name__ == "__main__":
    print(run_head(*map(Path, sys.argv[1:3]), HERE)[0])
