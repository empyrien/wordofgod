"""Prepare the separate five-span editorial exercise without a numerical search."""

import sys
from pathlib import Path
from collections import Counter
from sample_texts import (
    exclusions,
    firsts,
    lang,
    paras,
    records,
    source_map,
    table,
    tag,
    vocab,
    write,
)


def prompt(code):
    langname = {"ar": "literary Arabic", "fa": "literary Persian"}[code]
    return f"""Act as a careful editor of {langname}. These are two unrelated public historical passages. For each, make up to FOUR distinct readings by omission alone. Keep actual written words verbatim and in order, including separate particles. Choose on the basis of grammar and connected, specific meaning. These are editing exercises, not quotations. A longer sentence may be open at the edges. Do not supply missing words, change negations or silently complete thoughts. Avoid a list or refrain. Aim for different thoughts if possible. No tools.

Each reading has EXACTLY FIVE spans of consecutive words, numbered from 1, both ends inclusive. The first must start at position 2 through 10. Omit from 1 through 9 words between each two spans. Each span must have 2 through 7 words. Keep at least 20 words altogether. The fifth span must END from 46 through 60. Check all bounds. Give one plain line per reading, just the actual passage ID followed by five inclusive ranges in ASCII numerals and hyphens. Example of FORMAT ONLY, no preference for these numbers
V00 4-9 15-19 25-28 35-41 48-53
If no good reading exists print the passage ID and NONE. No commentary or transcription.
"""


def run(raw, out, private):
    omit = exclusions()
    for table_name in ["targets", "pair-sites", "fold-sites", "residue-sample", "edge-counts"]:
        omit.update(r["pin"] for r in table(out, table_name))
    families = {family for pin, family, *_ in records(raw, ("BH",)) if pin in omit}
    allowed = firsts(raw, "BH") - omit
    forms, _ = vocab(raw)
    pool = []
    for pin, family, _, bounds, ids in records(raw, ("BH",)):
        if pin not in allowed or family in families:
            continue
        for j, start, part in paras(bounds, ids):
            if j < 3 or len(part) < 145:
                continue
            text = [forms[x] for x in part]
            language = lang(text[:60])
            if language in ("ar", "fa") and language == lang(text):
                pool.append((tag(f"five28/{pin}/{j}"), language, pin, family, j, start, len(part)))
    counts = Counter()
    rows = []
    seen = set()
    for digest, code, pin, fam, j, start, n in sorted(pool):
        i = counts[code]
        if fam in seen or i >= 8:
            continue
        seen.add(fam)
        counts[code] += 1
        key = f"V{1 + i + 8 * (code == 'fa'):02}"
        rows.append((key, "F", code, i // 2 + 1, pin, fam, j, start, n, digest))
    assert counts == Counter(ar=8, fa=8)
    src = source_map(raw, {r[4] for r in rows})
    packs = {}
    for key, _, code, k, pin, fam, j, start, n, digest in sorted(rows):
        words = src[pin][2][start : start + 60]
        assert len(words) == 60
        line = " ".join(f"{i}={w}" for i, w in enumerate(words, 1))
        packs.setdefault(f"fiveedit-{code}{k}", []).append(f"{key} {line}")
    tasks = []
    for name, sections in sorted(packs.items()):
        assert len(sections) == 2
        content = prompt(name[-3:-1]) + "\n" + "\n\n".join(sections) + "\n"
        (private / (name + ".txt")).write_text(content, encoding="utf-8")
        tasks.append((name, tag(content)))
    write(out, "fiveedit-tasks", "name sha256", tasks)
    write(
        out,
        "five-targets",
        "id set lang packet pin family paragraph offset words priority",
        sorted(rows),
    )
    print("New targets", counts, "eligible paragraphs", Counter(x[1] for x in pool))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
