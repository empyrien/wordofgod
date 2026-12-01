"""Run the single follow-up specified in followup.md on Súriy-i-Haykal ¶¶1–101."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from original import words, VALUES, rotation_result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_html", type=Path)
    source = parser.parse_args().source_html
    pattern = r'<p\b[^>]*>\s*<a class="brl-pnum brl-transient brl-unnumbered">(\d+)</a>(.*?)</p>'
    paragraphs = re.findall(pattern, source.read_text(), re.S)
    if [int(n) for n, p in paragraphs] != list(range(1, 102)):
        raise ValueError("Expected numbered paragraphs 1–101 in order")
    sections = []
    for _, fragment in paragraphs:
        cleaned = re.sub(r"<sup\b[^>]*>.*?</sup>", "", fragment, flags=re.S)
        sections.append(words(html.unescape(re.sub(r"<[^>]+>", "", cleaned))))
    table = {**VALUES, "ء":0}
    values = [sum(table[c] for c in w) for section in sections for w in section]
    result = dict(source="https://www.bahai.org/fa/library/authoritative-texts/bahaullah/summons-lord-hosts/3",
                  sha256=hashlib.sha256(source.read_bytes()).hexdigest(), paragraphs=len(sections),
                  convention="omit free hamza", **rotation_result(values, list(map(len, sections)), 19))
    output = json.dumps(result, indent=2)
    Path(__file__).with_name("transfer_results.json").write_text(output + "\n")
    print(output)


if __name__ == "__main__":
    main()
