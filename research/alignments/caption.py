"""Local reference frequencies for the after-the-fact 1073 match. See caption-plan.md."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

from sentences import WEIGHTS, vector, save, as_letters, value
from circle_text import START, ALT, printlist, para, cleanq, BASMALA
from kawthar import FULL
from rows import ROWS, WANTED, letters, num, get_record

SEED = 1901073
B = 99999


def random_keys(record):
    ids = list(record)
    counts = np.array([vector(letters(record[n])) for n in ids], dtype=np.int32)
    assert ids == [1, 2, 3, 4, 5, 6, 8, 9, 10]
    rng = np.random.default_rng(SEED)
    weights = np.array(WEIGHTS, dtype=np.int32)
    true = counts @ weights
    sims = rng.permuted(np.broadcast_to(weights, (B, 28)), axis=1) @ counts.T
    first, second = np.triu_indices(len(ids), 1)
    matches = sims[:, first] == sims[:, second]
    pair = []
    for j, (a, b) in enumerate(zip(first, second)):
        pair.append(
            [ids[a], ids[b], bool(true[a] == true[b]), int(matches[:, j].sum())]
        )
    stats = {}
    for key, mask in {
        "caption_vs_end": (first == 2) & (second == 8),
        "caption_vs_three": (first == 2) & (second >= 6),
        "caption_vs_all": (first == 2) | (second == 2),
        "all": first < 9,
    }.items():
        hits = int(matches[:, mask].any(axis=1).sum())
        stats[key] = {
            "tests": int(mask.sum()),
            "trials_matched": hits,
            "plus_one": (hits + 1) / (B + 1),
        }
    return {
        "seed": SEED,
        "trials": B,
        "values": list(zip(ids, true.tolist())),
        "groups": stats,
        "pairs": pair,
    }


def verses(path):
    lines = [
        s for s in Path(path).read_text(encoding="utf8").splitlines() if s[:1].isdigit()
    ]
    assert len(lines) == 6236 and sha256("\n".join(lines).encode()).hexdigest() == FULL
    for line in lines:
        a, b, t = line.split("|")
        yield int(a), int(b), t


def spans(path, keep):
    found = defaultdict(list)
    for a, b, raw in verses(path):
        ws = cleanq(raw).split()
        offset = 0
        if not keep and b == 1 and a not in (1, 9):
            assert ws[:4] == BASMALA.split()
            ws = ws[4:]
            offset = 4
        for i in range(len(ws)):
            k = 0
            for j in range(i, len(ws)):
                k += len(ws[j])
                if k > 19:
                    break
                if k == 19:
                    found[tuple(ws[i : j + 1])].append(
                        (
                            a,
                            b,
                            i + 1 + offset,
                            j + 1 + offset,
                            i == 0 and j + 1 == len(ws),
                        )
                    )
                    break
    return found


def windows(path, record, keep):
    found = spans(path, keep)
    targets = {k: num(v) for k, v in record.items() if k != 10}
    results = {}
    for label, test in {
        "all": lambda w, locs: True,
        "three_words": lambda w, locs: len(w) == 3,
        "verse": lambda w, locs: any(o[4] for o in locs),
    }.items():
        panel = {w: loc for w, loc in found.items() if test(w, loc)}
        values = {w: num("".join(w)) for w in panel}
        matches = {
            key: [panel[w] for w, v in values.items() if v == target]
            for key, target in targets.items()
        }
        results[label] = {
            "distinct": len(panel),
            "other_than_target": len(panel) - int(tuple(ROWS[2].split()) in panel),
            "same_as_heading": len(matches[3]),
            "same_as_any": sum(v in targets.values() for v in values.values()),
            "matched_locations": matches,
        }
    return results


def proposed(path):
    answers = printlist(path)
    parts = para(path, 69).split(" ثم ")
    counts = []
    for n, (part, first) in enumerate(zip(parts, START), 1):
        prefix, answer = part.split(first, 1)
        prefix = prefix.strip()
        if n == 1:
            prefix = prefix.split("ان اردت ")[1].removesuffix(" فاكتب")
        assert letters(first + answer) == letters(answers[n])
        counts.append(
            [n, prefix, num(prefix), num(answers[n]), num(ALT.get(n, answers[n]))]
        )
    return counts


def variants(path):
    v = next(t for a, b, t in verses(path) if (a, b) == (1, 6))
    assert cleanq(v) == ROWS[2]
    return {
        "caption_parts": [num(t) for t in WANTED.split()],
        "verse_parts": [num(t) for t in ROWS[2].split()],
        "maqsurah_as_alif": num("دعاا حفظ"),
        "arabic_hamza": num("دعاء حفظ"),
        "omit_ya": num("دعا حفظ"),
        "verse_with_shadda": value(vector(as_letters(v, "shadda"))),
        "verse_defective": num("اهدنا الصرط المستقيم"),
        "worded_PI_verse_with_shadda": value(vector(as_letters(ROWS[2], "shadda"))),
    }


def main(path, q, out):
    record = get_record(path)
    assert record[3] == WANTED
    for i, x in enumerate(ROWS, 8):
        assert letters(record[i]) == letters(x) * 2
        record[i] = x
    d = dict(
        collision=random_keys(record),
        proposals=proposed(path),
        variants=variants(q),
        verses=windows(q, record, False),
        verses_with_preface=windows(q, record, True),
    )
    save(Path(out) / "caption.json", d)


if __name__ == "__main__":
    main(*sys.argv[1:])
