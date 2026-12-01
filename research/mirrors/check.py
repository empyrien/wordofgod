"""Test a nineteen-passage vocabulary mirror in the official original Hidden Words."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paired"))
from hidden_words import SOURCES, clean_text

FOLD = str.maketrans("أإآٱكیى", "ااااکيي")
LABELS = {71: "Arabic", 82: "Persian"}


def words(text):
    chars = []
    for ch in unicodedata.normalize("NFKC", text).translate(FOLD):
        if unicodedata.category(ch).startswith("M") or ch in "ـ\u200c\u200d":
            continue
        chars.append(ch if ch.isalpha() and "ARABIC" in unicodedata.name(ch, "") else " ")
    return "".join(chars).split()


def read_parts(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCES["ar"][1]:
        raise ValueError("Source differs from the studied Arabic/Persian edition")
    result = {}
    for parent in ET.fromstring(data).iter():
        items = [c for c in parent if len(c) and clean_text(c[0]).isdigit()]
        if len(items) not in LABELS:
            continue
        part = LABELS[len(items)]
        if part in result or [int(clean_text(c[0])) for c in items] != list(range(1, len(items) + 1)):
            raise ValueError("Unexpected part or passage order")
        passages = []
        for n, item in enumerate(items, 1):
            extra = part == "Persian" and n in (19, 36, 47)
            if len(item) != (4 if extra else 3):
                raise ValueError(f"Inspect the original layout at {part} {n}")
            passages.append(words(clean_text(item[2])))
        result[part] = passages
    if set(result) != set(LABELS.values()):
        raise ValueError("Both original parts are required")
    return result


def reflect(block, center):
    key = {word for word in block[center] if len(word) >= 4}
    hits = []
    for n, body in enumerate(block):
        if n == center:
            continue
        hit = next(((i, word) for i, word in enumerate(body, 1) if word in key), None)
        hits.append(hit)
    return hits


def check_control():
    # Invented Arabic for checking extraction and the behavior of a missing word.
    target = words("تعلموا فضيلة الصدق واكتبوا كلمات نافعة واحفظوا كرامة الناس واطلبوا مشورة الحكماء وراجعوا أفكاركم بعناية وشاركوا ثمار عملكم")
    if len(target) != 18 or min(map(len, target)) < 4:
        raise ValueError("Unexpected control text")
    block = [target] + [["علامة", word] for word in target]
    assert reflect(block, 0) == [(2, word) for word in target]
    block[7] = ["علامة"]
    assert reflect(block, 0)[6] is None


def analyze(passages):
    groups, possible = [], []
    for start in range(0, len(passages) - 18, 19):
        block = passages[start:start + 19]
        sizes = [len({w for w in body if len(w) >= 4}) for body in block]
        candidates = [0] + sorted(range(1, 19), key=lambda i: (abs(sizes[i] - sizes[0]), i))[:4]
        counts = [sum(h is not None for h in reflect(block, c)) for c in candidates]
        possible.append(counts)
        slots = []
        for n, hit in enumerate(reflect(block, 0), start + 2):
            slots.append({"passage": n, "body_word": hit[0], "word": hit[1]} if hit else {"passage": n})
        groups.append({"opening": start + 1, "candidate_centers": [start + i + 1 for i in candidates],
                       "eligible_vocabulary_sizes": [sizes[i] for i in candidates],
                       "center_hit_counts": counts, "slots": slots})
    scores = [sum(s) for s in itertools.product(*possible)]
    observed = sum(c[0] for c in possible)
    tail = sum(s >= observed for s in scores)
    return {"passages": len(passages), "unused_tail": len(passages) % 19, "blocks": groups,
            "slots": 18 * len(groups), "observed": observed, "comparison_mean": statistics.mean(scores),
            "comparison_draws": len(scores), "draws_at_least_observed": tail, "p_upper": tail / len(scores)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xhtml", type=Path)
    args = parser.parse_args()
    check_control()
    results = {part: analyze(passages) for part, passages in read_parts(args.xhtml).items()}
    lo, hi = sorted(results.values(), key=lambda r: r["p_upper"])
    lo["p_holm"] = min(1., 2 * lo["p_upper"])
    hi["p_holm"] = max(lo["p_holm"], hi["p_upper"])
    payload = {"source": SOURCES["ar"][0], "sha256": SOURCES["ar"][1], "control_recovered": 18,
               "scope": "Edition parts; body_word counts all normalized tokens from 1.", "results": results}
    (HERE / "results.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    for label, result in results.items():
        print(label, {k: v for k, v in result.items() if k != "blocks"})
        for group in result["blocks"]:
            print(group["opening"], [s["word"] for s in group["slots"] if "word" in s])


if __name__ == "__main__":
    main()
