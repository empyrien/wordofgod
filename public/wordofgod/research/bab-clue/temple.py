"""Extract the explicitly named letters and nouns in Súriy-i-Haykal ¶¶37–46."""

import argparse
import hashlib
import html
from itertools import product
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "aqdas"))
from original import words

NAMES = {"هاء": "ه", "ياء": "ي", "كاف": "ك", "لام": "ل"}
NUMBERED = re.compile(
    r'<p\b[^>]*>\s*<a class="brl-pnum brl-transient brl-unnumbered">(\d+)</a>(.*?)</p>', re.S
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="official Arabic Haykal HTML page 3")
    data = parser.parse_args().source.read_bytes()
    edition = json.loads((HERE.parent / "aqdas" / "transfer_results.json").read_text())
    if hashlib.sha256(data).hexdigest() != edition["sha256"]:
        raise ValueError("Input differs from the cited edition")
    paragraphs = [(int(number), body) for number, body in NUMBERED.findall(data.decode("utf-8"))]
    if [number for number, _ in paragraphs] != list(range(1, 102)):
        raise ValueError("Incomplete source or unexpected chapter numbering")
    rows = []
    skipped = []
    for number, body in paragraphs[36:46]:
        clean = re.sub(r"<sup\b[^>]*>.*?</sup>", "", body, flags=re.S)
        tokens = words(html.unescape(re.sub(r"<[^>]+>", "", clean)))
        if tokens[:2] != ["ان", "يا"] or tokens[2] not in NAMES:
            skipped.append(number)
            continue
        name = tokens[2]
        letter = NAMES[name]
        surface = tokens[4] if tokens[3] == "اسمي" else tokens[3]
        if not surface.startswith("ال") or len(surface) <= 2:
            raise ValueError(f"Expected a definite noun in paragraph {number}")
        noun = surface[2:]
        anchor = re.search(r'<a id="(\d+)" class="brl-location"', body).group(1)
        rows.append({"paragraph": number, "anchor": anchor, "letter_name": name, "letter": letter,
                     "definite_noun": surface, "word": noun,
                     "target_positions": [i for i, ch in enumerate(noun, 1) if ch == letter]})
    if len(rows) != 4:
        raise ValueError(f"Expected four explicit letter addresses, found {len(rows)}")
    target = "".join(row["letter"] for row in rows)
    nouns = [row["word"] for row in rows]
    raw_initials = "".join(row["definite_noun"][0] for row in rows)
    initials = "".join(noun[0] for noun in nouns)
    choices = {}
    for indexes in product(*(range(1, len(noun) + 1) for noun in nouns)):
        label = ",".join(map(str, indexes))
        choices[label] = "".join(noun[i - 1] for noun, i in zip(nouns, indexes))
    results = {
        "source_url": edition["source"], "sha256": edition["sha256"],
        "protocol_sha256": hashlib.sha256((HERE / "protocol.md").read_bytes()).hexdigest(),
        "paragraphs": [37, 46], "addresses": rows, "skipped_paragraphs": skipped,
        "named_letters": target, "noun_initials": initials, "surface_initials": raw_initials,
        "matches": sum(a == b for a, b in zip(initials, target)),
        "possible_position_choices": len(choices),
        "choices_spelling_target": [label for label, output in choices.items() if output == target],
        "all_position_choices": choices,
    }
    (HERE / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
    for key in ["named_letters", "noun_initials", "surface_initials", "matches",
                "possible_position_choices", "choices_spelling_target"]:
        print(f"{key}: {results[key]}")


if __name__ == "__main__":
    main()
