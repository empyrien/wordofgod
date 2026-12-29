"""Ask for an Arabic condition, with its consequence visible only in the first work."""

import string
import sys
from pathlib import Path
from sample_texts import paras, source_map, tag, write

KEYS = ("BH00223", "BH00336")
LETTERS = string.ascii_uppercase
INTRO = """You are a literary Arabic reader preparing original-language editing exercises. Each ID marks a different text. Each Arabic word carries a two-letter label used only to identify it. Choose words by omission in printed order, without changing spelling, moving words, supplying missing words, or using information from another excerpt. Rereading unwritten short vowels is allowed. Ignore recitation breaks. Do not use tools.
"""
BOTH = """For each ID find up to THREE distinct intelligible six-word Arabic conditional sentences. Select exactly three words from A as a complete condition (شرط such as 'if A does X' or 'whoever does X'), then exactly three from B as its grammatical and meaningful consequence (جواب الشرط). Require specific meaning, a sensible link, and a defensible antecedent for any pronoun. Avoid formulaic praise. An independent particle written separately counts as one word. If impossible use NONE. Only give one line per selection with the ID and six labels separated by spaces, first three from A, last three from B. A missing case looks like H00 NONE. No headings, comments, word transcriptions or explanations.
"""
HALF = """For each ID find up to THREE distinct promising three-word Arabic conditions (شرط such as 'if A does X' or 'whoever does X') that could introduce a meaningful statement. Choose exactly three words including the conditional particle. Each opening must make sense in isolation apart from needing its consequence. Avoid pronouns needing an antecedent and avoid formulaic praise. An independent particle written separately counts as one word. If impossible use NONE. Only give one line per selection with the ID and three labels separated by spaces. A missing case looks like B00 NONE. No headings, comments, word transcriptions, consequences or explanations.
"""


def positions(n):
    h = (n - 10) // 2
    return tuple(range(6, 6 + h)), tuple(range(n - 4 - h, n - 4))


def codes(labels, size, panel):
    assert size <= 26 * 26
    names = (x + y for x in LETTERS for y in LETTERS)
    return sorted(names, key=lambda z: tag(f"labels/{panel}/{labels}/{z}"))[:size]


def run(raw, out, private):
    src = source_map(raw, set(KEYS))
    addresses = []
    prompts = []
    for letter, p in zip("HB", KEYS):
        ends, seq, words = src[p]
        pages = []
        for j, offset, par in paras(ends, seq):
            if len(par) < 60:
                continue
            a, b = positions(len(par))
            item = f"{letter}{j:02}"
            addresses.append([item, p, j, offset, len(par), len(a)])
            pages.append((item, offset, a, b))
        assert len(pages) == 17
        for panel in (1, 2):
            # Reorder sources and independently relabel the displayed words.
            order = sorted(pages, key=lambda r: tag(f"fold/{panel}/{r[0]}"))
            for pile in range(4):
                lines = []
                ids = []
                for item, offset, a, b in order[pile::4]:
                    ids.append(item)
                    keys = codes(item, len(a) * (2 if letter == "H" else 1), panel)
                    row = [item]

                    def section(prefix, idx, marks):
                        return (
                            prefix
                            + " "
                            + " ".join(f"{k}={words[offset + i - 1]}" for i, k in zip(idx, marks))
                        )

                    row.append(section("A", a, keys[: len(a)]))
                    if letter == "H":
                        row.append(section("B", b, keys[len(a) :]))
                    lines.append("\n".join(row))
                name = f"fold-{letter.lower()}{pile + 1}-{panel}"
                task = INTRO + (BOTH if letter == "H" else HALF) + "\n" + "\n\n".join(lines) + "\n"
                (private / (name + ".txt")).write_text(task, encoding="utf8")
                prompts.append((name, panel, " ".join(ids), tag(task)))
    write(out, "fold-sites", "item pin paragraph offset words half", addresses)
    write(out, "fold-tasks", "name panel items sha256", prompts)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
