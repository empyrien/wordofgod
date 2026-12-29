"""Pick target paragraphs and prepare the editor's limited view. No source lookup."""

import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))
from across import lang, paras, records, source_map, tag, vocab, write


def read_csv(f):
    with f.open(encoding="utf8", newline="") as fd:
        return list(csv.DictReader(fd))


def table(out, name):
    return read_csv(out / (name + ".csv"))


def exclusions():
    old = HERE.parent / "short-readings" / "data"
    return {"BH00001", "BB00003", "BH02252"} | {
        r["work"] for f in ["trail-blocks", "trail-excluded"] for r in table(old, f)
    }


def firsts(raw, author):
    first = {}
    for pin, family, *_ in records(raw, (author,)):
        first[family] = min(first.get(family, pin), pin)
    return set(first.values())


def prompt(code):
    language = {"ar": "literary Arabic", "fa": "literary Persian"}[code]
    return f"""Act as a careful editor of {language}. Below are four unrelated, numbered excerpts from public historical literature. For each produce up to SIX distinct, strong, short readings by omission alone. They are exercises, not quotations. No tools. Choose on the basis of grammar and connected, specific meaning only. Keep the original order and original written words, even separate particles. No missing interior words, no supplied nouns, no silent emendations. A longer sentence may be open at its very edges, but avoid cuts that give only a list, refrain or unfinished phrase. Preserve negations, voices and meaningful antecedents. Aim for genuinely different thoughts if possible.

Each result is EXACTLY THREE spans of consecutive words. Ranges are 1-based and inclusive. The first span starts at word 2 through 10. Leave 1 through 9 unselected words BETWEEN spans. Keep 2 through 7 words per span, at least 12 words altogether. The third span must END from 28 through 38. Check every constraint. A possible FORMAT (not preferred ranges) is T00 3-7 14-17 26-31. Use the actual passage IDs. Return one plain line per reading, only ID plus three ranges with ASCII numerals and hyphens. If a passage has no good options print its ID and NONE. Do not print explanations or transcriptions.
"""


def run(raw, out, private):
    forms, _ = vocab(raw)
    omit = exclusions()
    chosen = firsts(raw, "BH") - omit
    candidates = []
    for pin, fam, _, ends, seq in records(raw, ("BH",)):
        if pin not in chosen:
            continue
        for j, start, paragraph in paras(ends, seq):
            if j < 3 or len(paragraph) < 145:
                continue
            norm = [forms[x] for x in paragraph]
            language = lang(norm)
            if language not in ("ar", "fa") or language != lang(norm[:38]):
                continue
            candidates.append(
                (tag(f"pairs28/pick/{pin}/{j}"), language, pin, fam, j, start, len(paragraph))
            )
    counts = Counter(x[1] for x in candidates)
    entries = []
    used = set()
    tally = Counter()
    for digest, language, pin, fam, j, start, length in sorted(candidates):
        if fam in used or tally[language] >= 16:
            continue
        used.add(fam)
        k = tally[language]
        tally[language] += 1
        group = "AB"[k // 8]
        arm = 0 if language == "ar" else 1
        key = f"T{1 + k + arm * 16:02}"
        entries.append([key, group, language, k // 4 + 1, pin, fam, j, start, length, digest])
    assert tally == Counter(ar=16, fa=16)
    src = source_map(raw, used_pins := {x[4] for x in entries})
    assert len(used_pins) == 32
    packets = {}
    for key, group, language, index, pin, fam, j, start, length, digest in sorted(entries):
        packet = f"editor-{language}{index}"
        words = src[pin][2][start : start + 38]
        line = " ".join(f"{i}={w}" for i, w in enumerate(words, 1))
        packets.setdefault(packet, []).append(f"{key} {line}")
    prompts = []
    for name, sections in sorted(packets.items()):
        assert len(sections) == 4
        text = prompt(name[-3:-1]) + "\n" + "\n\n".join(sections) + "\n"
        (private / (name + ".txt")).write_text(text, encoding="utf-8")
        prompts.append((name, tag(text)))
    write(out, "editors", "packet prompt", prompts)
    write(
        out,
        "targets",
        "id set lang packet pin family paragraph offset words priority",
        sorted(entries),
    )
    write(
        out,
        "eligible",
        "lang paragraphs records",
        [
            (kind, counts[kind], len({x[2] for x in candidates if x[1] == kind}))
            for kind in ("ar", "fa")
        ],
    )
    print(len(used), "records in", len(packets), "packets", counts)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
