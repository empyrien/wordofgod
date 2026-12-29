"""Optional check against locally held prompts and replies, with no network access."""

import argparse
from collections import Counter
from pathlib import Path
import re

from sample_texts import table, tag

GRADE = re.compile(r"([0-9a-fA-F]{9})[\s|:,-]+([0123])(?:[\s|:.,-]+.*)?")


def parse_line(row, line):
    text = (
        line.strip()
        .strip("|")
        .strip()
        .replace("**", "")
        .replace("\u200e", "")
        .replace("\u200f", "")
    )
    if "score" in row:
        m = GRADE.fullmatch(text)
        assert m and m[1].lower() == row["id"] and m[2] == row["score"]
    elif "bounds" in row:
        name, value = text.split(maxsplit=1)
        value = value.replace("–", "-").replace("—", "-")
        assert name == row["target"]
        assert (
            value == "NONE"
            if row["flag"] == "none"
            else re.fullmatch(r"[0-9-]+(?: [0-9-]+)*", value)
        )
        assert " ".join(re.findall(r"[0-9]+", value)) == row["bounds"]
    else:
        name, *codes = text.split()
        assert name == row["item"]
        assert " ".join(codes) == ("NONE" if row["flag"] == "none" else row["codes"])


def check(index, root):
    if not __debug__:
        raise RuntimeError("Run Python without -O")
    by_name = {}
    for f in sorted(index.glob("*-sessions.csv")):
        for r in table(index, f.stem):
            who = r["packet"]
            assert who not in by_name and re.fullmatch(r"[a-z0-9-]+", who)
            folder = root / who
            prompt = (folder / "question.txt").read_text(encoding="utf8")
            answer = (folder / "answer.txt").read_text(encoding="utf8").strip()
            assert tag(prompt) == r["prompt"] and tag(answer) == r["answer"], who
            by_name[who] = [line for line in answer.splitlines() if line.strip()]
    # Check the association between saved ID, text line and actual grade or proposal.
    used = Counter()
    for suffix in ("grades", "proposals"):
        for f in sorted(index.glob("*-" + suffix + ".csv")):
            for r in table(index, f.stem):
                key = (r["packet"], r["digest"])
                lines = [line for line in by_name[key[0]] if tag(line) == key[1]]
                assert used[key] < len(lines), key
                parse_line(r, lines[used[key]])
                used[key] += 1
    remarks = table(index, "reviewer-notes")
    for row in remarks:
        n, stamp = row["packet"], row["digest"]
        matches = [s for s in by_name[n] if tag(s) == stamp]
        assert len(matches) == 1 and not GRADE.match(matches[0])
        assert "working directory" in matches[0] and "rearranged" in matches[0]
        assert (n, stamp) not in used
        used[n, stamp] += 1
    unseen = (
        Counter(
            (k, tag(line))
            for k, lines in by_name.items()
            if not k.startswith("design-")
            for line in lines
        )
        - used
    )
    print(
        len(by_name),
        "replies checked.",
        sum(used.values()) - len(remarks),
        "observations agree.",
        len(remarks),
        "notes accounted for.",
    )
    if unseen:
        raise ValueError("Unassigned nonempty lines in " + str(sorted({k for k, d in unseen})))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    check(Path(__file__).resolve().parent / "data", parser.parse_args().root)
